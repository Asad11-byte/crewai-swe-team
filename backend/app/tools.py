import os
import subprocess

from crewai.tools import BaseTool
from pydantic import BaseModel, Field

# NOTE: we implement FileRead/FileWrite/DirectoryRead ourselves instead of
# pulling in `crewai-tools`, which drags in beautifulsoup4, PyMuPDF,
# python-docx, pytube, tiktoken and youtube-transcript-api as unconditional
# dependencies (for tools like YoutubeVideoSearchTool/PDFSearchTool that we
# never use). These three do exactly what we need in ~20 lines each.


class ReadFileInput(BaseModel):
    file_path: str = Field(..., description="Path to the file to read (relative or absolute)")


class ReadFileTool(BaseTool):
    name: str = "read_file"
    description: str = "Read and return the full text content of a file."
    args_schema: type[BaseModel] = ReadFileInput

    def _run(self, file_path: str) -> str:
        try:
            with open(file_path, "r", errors="replace") as f:
                return f.read()
        except Exception as e:  # noqa: BLE001
            return f"Error reading file '{file_path}': {e}"


class WriteFileInput(BaseModel):
    file_path: str = Field(..., description="Path to the file to write (relative or absolute)")
    content: str = Field(..., description="Full text content to write to the file")


class WriteFileTool(BaseTool):
    name: str = "write_file"
    description: str = (
        "Write text content to a file, creating parent directories as needed. "
        "Overwrites the file if it already exists."
    )
    args_schema: type[BaseModel] = WriteFileInput

    def _run(self, file_path: str, content: str) -> str:
        try:
            parent = os.path.dirname(file_path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(file_path, "w") as f:
                f.write(content)
            return f"Wrote {len(content)} characters to '{file_path}'."
        except Exception as e:  # noqa: BLE001
            return f"Error writing file '{file_path}': {e}"


class ListDirectoryInput(BaseModel):
    directory_path: str = Field(..., description="Path to the directory to list")


class ListDirectoryTool(BaseTool):
    name: str = "list_directory"
    description: str = "List all files (recursively) inside a directory."
    args_schema: type[BaseModel] = ListDirectoryInput

    def _run(self, directory_path: str) -> str:
        try:
            files = []
            for root, _, filenames in os.walk(directory_path):
                for fn in filenames:
                    files.append(os.path.relpath(os.path.join(root, fn), directory_path))
            if not files:
                return f"'{directory_path}' is empty or does not exist yet."
            return "\n".join(sorted(files))
        except Exception as e:  # noqa: BLE001
            return f"Error listing directory '{directory_path}': {e}"


class ShellCommandInput(BaseModel):
    command: str = Field(
        ..., description="Shell command to run inside the project's working directory"
    )


class RunShellCommandTool(BaseTool):
    """Runs a shell command inside a fixed working directory (one per job) and
    returns stdout/stderr. Used by the Developer (to sanity-check code runs),
    QA Engineer (to actually execute pytest), and Coverage Reviewer (to run
    coverage.py) agents."""

    name: str = "run_shell_command"
    description: str = (
        "Run a shell command inside the project's working directory and return "
        "its exit code, stdout and stderr. Use this to run python scripts, "
        "pytest, or coverage tools. Do not use for anything destructive."
    )
    args_schema: type[BaseModel] = ShellCommandInput
    cwd: str = ""

    def _run(self, command: str) -> str:
        try:
            result = subprocess.run(
                command,
                shell=True,
                cwd=self.cwd,
                capture_output=True,
                text=True,
                timeout=60,
            )
            stdout = result.stdout[-4000:]
            stderr = result.stderr[-4000:]
            return (
                f"EXIT CODE: {result.returncode}\n"
                f"STDOUT:\n{stdout}\n"
                f"STDERR:\n{stderr}"
            )
        except subprocess.TimeoutExpired:
            return "Command timed out after 60 seconds."
        except Exception as e:  # noqa: BLE001
            return f"Error running command: {e}"