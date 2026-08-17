from crewai import Task

from .models import FeatureList


def build_delivery_tasks(agents: dict, requirements_text: str, job_dir: str):
    extract_task = Task(
        description=(
            "Here is a requirements document:\n\n"
            f"---\n{requirements_text}\n---\n\n"
            "Extract a structured, prioritized list of features implied by this "
            "document. Each feature needs a short name, a one-sentence "
            "description, and a priority of 'must', 'should', or 'could'."
        ),
        expected_output="A JSON list of features with name, description, and priority.",
        agent=agents["feature_extractor"],
        output_pydantic=FeatureList,
    )

    architect_task = Task(
        description=(
            "Using the extracted feature list, design a minimal architecture "
            "for a small Python prototype. This is a learning/demo project, "
            "not a production system, so keep it small: a handful of "
            "modules/files at most, no unnecessary layers. Specify the "
            "file/module structure, the responsibility of each module, and how "
            "they interact. Be concrete about filenames, since a developer will "
            "implement this exactly as specified."
        ),
        expected_output=(
            "A markdown architecture document listing concrete files to create "
            "and what each file/module is responsible for."
        ),
        agent=agents["architect"],
        context=[extract_task],
    )

    implement_task = Task(
        description=(
            f"Implement the architecture as real, working Python files inside "
            f"the directory '{job_dir}'. Write every file using your "
            f"file-writing tool, do not just describe the code. Keep the "
            f"implementation minimal but functional and self-contained "
            f"(standard library preferred; avoid heavy external dependencies "
            f"unless truly necessary). Include a short README.md explaining "
            f"how to run it."
        ),
        expected_output=(
            "Confirmation of every file written to disk, with a one-line "
            "description of each."
        ),
        agent=agents["developer"],
        context=[architect_task],
    )

    qa_task = Task(
        description=(
            f"Inside the directory '{job_dir}', write a pytest test suite "
            f"covering the implemented features, then ACTUALLY RUN the tests "
            f"using your shell tool (e.g. 'python -m pytest -v'). Report the "
            f"real pass/fail output verbatim, do not fabricate results. If "
            f"tests fail, report exactly which ones and why."
        ),
        expected_output=(
            "Test files written to disk plus the actual pytest run output and "
            "a summary."
        ),
        agent=agents["qa_tester"],
        context=[implement_task],
    )

    return extract_task, architect_task, implement_task, qa_task


def build_review_tasks(agents: dict, job_dir: str, qa_task: Task):
    common_prefix = (
        f"The implementation to review lives in the directory '{job_dir}'. "
        f"Read the relevant files using your tools before giving findings. "
    )

    security_task = Task(
        description=common_prefix
        + (
            "Review it for SECURITY issues only: injection vulnerabilities, "
            "auth/authz flaws, hardcoded secrets or poor secrets handling, and "
            "unsafe deserialization. Do not comment on anything outside this "
            "scope."
        ),
        expected_output=(
            "A list of security findings, each with severity, location, "
            "description, and suggested fix. If none found, say so explicitly."
        ),
        agent=agents["security_reviewer"],
        context=[qa_task],
        async_execution=True,
    )

    perf_task = Task(
        description=common_prefix
        + (
            "Review it for PERFORMANCE issues only: algorithmic complexity "
            "problems, N+1 query/loop patterns, and unnecessary allocation in "
            "hot paths. Do not comment on anything outside this scope."
        ),
        expected_output=(
            "A list of performance findings, each with severity, location, "
            "description, and suggested fix. If none found, say so explicitly."
        ),
        agent=agents["perf_reviewer"],
        context=[qa_task],
        async_execution=True,
    )

    maint_task = Task(
        description=common_prefix
        + (
            "Review it for MAINTAINABILITY issues only: poor naming, tight "
            "coupling between modules, and dead or unnecessary abstractions. "
            "Do not comment on anything outside this scope."
        ),
        expected_output=(
            "A list of maintainability findings, each with severity, location, "
            "description, and suggested fix. If none found, say so explicitly."
        ),
        agent=agents["maintainability_reviewer"],
        context=[qa_task],
        async_execution=True,
    )

    coverage_task = Task(
        description=common_prefix
        + (
            "Review the test suite against the implementation. Identify what "
            "functionality is untested, and what code is structurally hard to "
            "test as currently written (e.g. tight coupling to I/O, hidden "
            "global state). Do not comment on anything outside this scope."
        ),
        expected_output=(
            "A list of coverage findings, each with severity, location, "
            "description, and suggested fix. If none found, say so explicitly."
        ),
        agent=agents["coverage_reviewer"],
        context=[qa_task],
        async_execution=True,
    )

    synthesis_task = Task(
        description=(
            "You have four independent review reports: security, performance, "
            "maintainability, and test coverage. Merge them into a single "
            "prioritized report: sort all findings by severity (critical, "
            "high, medium, low), deduplicate overlapping points, and add a "
            "2-3 sentence executive summary at the top."
        ),
        expected_output="A single merged, prioritized markdown review report.",
        agent=agents["tech_lead"],
        context=[security_task, perf_task, maint_task, coverage_task],
    )

    return security_task, perf_task, maint_task, coverage_task, synthesis_task
