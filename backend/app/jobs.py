import time
import uuid
from typing import Any, Dict

# In-memory job store. Fine for a single-process prototype; swap for Redis/DB
# if you ever need multiple workers or persistence across restarts.
JOBS: Dict[str, Dict[str, Any]] = {}


def create_job() -> str:
    job_id = str(uuid.uuid4())[:8]
    JOBS[job_id] = {
        "id": job_id,
        "status": "queued",
        "logs": [],
        "result": {},
        "error": None,
        "created_at": time.time(),
    }
    return job_id


def log(job_id: str, message: str) -> None:
    if job_id not in JOBS:
        return
    JOBS[job_id]["logs"].append({"t": time.time(), "msg": message})


def set_status(job_id: str, status: str) -> None:
    if job_id not in JOBS:
        return
    JOBS[job_id]["status"] = status
    log(job_id, f"stage -> {status}")


def set_result(job_id: str, key: str, value: Any) -> None:
    if job_id not in JOBS:
        return
    JOBS[job_id]["result"][key] = value


def get_job(job_id: str):
    return JOBS.get(job_id)
