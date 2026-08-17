import crewai.llms.cache as _crewai_cache

# Disable CrewAI from injecting 'cache_breakpoint' into Groq payloads
_crewai_cache.mark_cache_breakpoint = lambda msg: msg


import os
import traceback

from crewai import Crew, Process

from .agents import build_agents
from .jobs import JOBS, log, set_result, set_status
from .tasks import build_delivery_tasks, build_review_tasks

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "job_data"))


def run_pipeline(job_id: str, requirements_text: str) -> None:
    job_dir = os.path.join(BASE_DIR, job_id, "project")
    os.makedirs(job_dir, exist_ok=True)

    try:
        agents = build_agents(job_dir)

        # ---------- Delivery pipeline (sequential: 1 -> 2 -> 3 -> 4) ----------
        extract_task, architect_task, implement_task, qa_task = build_delivery_tasks(
            agents, requirements_text, job_dir
        )

        def make_callback(stage_label: str, result_key: str):
            def _cb(output):
                log(job_id, f"[done] {stage_label}")
                set_result(job_id, result_key, str(output))

            return _cb

        extract_task.callback = make_callback("Agent 1 - Feature Extraction", "features")
        architect_task.callback = make_callback("Agent 2 - Architecture", "architecture")
        implement_task.callback = make_callback("Agent 3 - Implementation", "implementation")
        qa_task.callback = make_callback("Agent 4 - QA Testing", "qa")

        delivery_crew = Crew(
            agents=[
                agents["feature_extractor"],
                agents["architect"],
                agents["developer"],
                agents["qa_tester"],
            ],
            tasks=[extract_task, architect_task, implement_task, qa_task],
            process=Process.sequential,
            verbose=True,
            cache=False
        )

        set_status(job_id, "running_delivery")
        delivery_crew.kickoff()

        # ---------- Review fan-out (5,6,7,8 in parallel -> synthesis) ----------
        set_status(job_id, "running_review")
        (
            security_task,
            perf_task,
            maint_task,
            coverage_task,
            synthesis_task,
        ) = build_review_tasks(agents, job_dir, qa_task)

        security_task.callback = make_callback("Agent 5 - Security Review", "security")
        perf_task.callback = make_callback("Agent 6 - Performance Review", "performance")
        maint_task.callback = make_callback("Agent 7 - Maintainability Review", "maintainability")
        coverage_task.callback = make_callback("Agent 8 - Coverage Review", "coverage")
        synthesis_task.callback = make_callback("Tech Lead - Synthesis", "final_report")

        review_crew = Crew(
            agents=[
                agents["security_reviewer"],
                agents["perf_reviewer"],
                agents["maintainability_reviewer"],
                agents["coverage_reviewer"],
                agents["tech_lead"],
            ],
            tasks=[security_task, perf_task, maint_task, coverage_task, synthesis_task],
            process=Process.sequential,
            verbose=True,
        )
        review_crew.kickoff()

        # ---------- Collect generated files ----------
        files = []
        for root, _, filenames in os.walk(job_dir):
            for fn in filenames:
                rel = os.path.relpath(os.path.join(root, fn), job_dir)
                files.append(rel)
        set_result(job_id, "files", sorted(files))
        set_result(job_id, "job_dir", job_dir)

        set_status(job_id, "done")

    except Exception as e:  # noqa: BLE001
        JOBS[job_id]["error"] = f"{e}\n{traceback.format_exc()}"
        set_status(job_id, "error")
