from crewai import Agent

from .config import DEFAULT_MODEL
from .tools import ListDirectoryTool, ReadFileTool, RunShellCommandTool, WriteFileTool


def build_agents(job_dir: str) -> dict:
    file_reader = ReadFileTool()
    file_writer = WriteFileTool()
    dir_reader = ListDirectoryTool()
    shell = RunShellCommandTool(cwd=job_dir)

    llm = DEFAULT_MODEL

    feature_extractor = Agent(
        role="Requirements Analyst",
        goal=(
            "Extract a clear, prioritized, structured feature list from the given "
            "requirements text. Never invent requirements not implied by the text."
        ),
        backstory=(
            "You are a meticulous business analyst with a decade of experience "
            "translating vague stakeholder requirements into precise, buildable "
            "feature lists. You never add scope that wasn't asked for."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    architect = Agent(
        role="Software Architect",
        goal=(
            "Design a minimal, coherent architecture (modules, interfaces, data "
            "flow, tech choices) that covers every feature in the feature list, "
            "sized appropriately for a small prototype, not an enterprise system."
        ),
        backstory=(
            "You are a pragmatic software architect who values simple, boring, "
            "well-understood designs over clever ones, and always scopes the "
            "architecture to match the size of the project."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    developer = Agent(
        role="Software Engineer",
        goal=(
            f"Implement the architecture faithfully as working Python code, "
            f"writing real files into the working directory '{job_dir}' using "
            f"your file tools. No scope creep beyond the architecture."
        ),
        backstory=(
            "You are a disciplined engineer who writes clean, working, minimal "
            "code that matches the spec exactly. You always write real files to "
            "disk instead of just describing them."
        ),
        tools=[file_writer, file_reader, dir_reader, shell],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    qa_tester = Agent(
        role="QA Engineer",
        goal=(
            "Write tests for the implementation, ACTUALLY RUN them using the "
            "shell tool, and report the real pass/fail results, never assumed "
            "or fabricated results."
        ),
        backstory=(
            "You are a skeptical QA engineer who trusts test output over code "
            "that 'looks right'. You always execute the test suite before "
            "reporting anything."
        ),
        tools=[file_writer, file_reader, dir_reader, shell],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    security_reviewer = Agent(
        role="Security Reviewer",
        goal=(
            "Find ONLY security issues: injection, auth/authz flaws, secrets "
            "handling, and unsafe deserialization. Ignore style, performance, "
            "and naming entirely."
        ),
        backstory="A focused application-security reviewer who stays strictly in lane.",
        tools=[file_reader, dir_reader],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    perf_reviewer = Agent(
        role="Performance Reviewer",
        goal=(
            "Find ONLY performance issues: algorithmic complexity problems, "
            "N+1 patterns, and unnecessary allocation in hot paths. Ignore "
            "security and naming entirely."
        ),
        backstory="A focused performance reviewer who stays strictly in lane.",
        tools=[file_reader, dir_reader],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    maintainability_reviewer = Agent(
        role="Maintainability Reviewer",
        goal=(
            "Find ONLY maintainability issues: poor naming, tight coupling "
            "between modules, and dead or unnecessary abstractions. Ignore "
            "security and performance entirely."
        ),
        backstory="A focused code-quality reviewer who cares about the next engineer who reads this.",
        tools=[file_reader, dir_reader],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    coverage_reviewer = Agent(
        role="Test Coverage Reviewer",
        goal=(
            "Identify what functionality is untested, and what code is "
            "structurally hard to test as currently written. Ignore all other "
            "concerns."
        ),
        backstory="A focused test-coverage reviewer who reads both the code and the tests closely.",
        tools=[file_reader, dir_reader, shell],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    tech_lead = Agent(
        role="Tech Lead",
        goal=(
            "Synthesize four independent review reports into a single "
            "prioritized report, deduplicated and sorted by severity."
        ),
        backstory="A tech lead who filters noise and surfaces what actually matters before merge.",
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    return {
        "feature_extractor": feature_extractor,
        "architect": architect,
        "developer": developer,
        "qa_tester": qa_tester,
        "security_reviewer": security_reviewer,
        "perf_reviewer": perf_reviewer,
        "maintainability_reviewer": maintainability_reviewer,
        "coverage_reviewer": coverage_reviewer,
        "tech_lead": tech_lead,
    }