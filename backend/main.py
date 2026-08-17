import os
import threading

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.crew_runner import run_pipeline
from app.jobs import create_job, get_job
from app.models import RunRequest

app = FastAPI(title="CrewAI SWE Team")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"status": "ok", "service": "crewai-swe-team-backend"}


@app.post("/api/jobs")
def create_job_endpoint(req: RunRequest):
    if not req.requirements.strip():
        raise HTTPException(400, "requirements text is empty")
    if not os.getenv("GROQ_API_KEY"):
        raise HTTPException(
            500,
            "GROQ_API_KEY is not set on the backend. Copy .env.example to .env "
            "and add your key, then restart the server.",
        )
    job_id = create_job()
    thread = threading.Thread(target=run_pipeline, args=(job_id, req.requirements), daemon=True)
    thread.start()
    return {"job_id": job_id}


@app.get("/api/jobs/{job_id}")
def get_job_endpoint(job_id: str):
    job = get_job(job_id)
    if not job:
        raise HTTPException(404, "job not found")
    return job


@app.get("/api/jobs/{job_id}/files/{file_path:path}")
def get_job_file(job_id: str, file_path: str):
    job = get_job(job_id)
    if not job:
        raise HTTPException(404, "job not found")
    job_dir = job.get("result", {}).get("job_dir")
    if not job_dir:
        raise HTTPException(404, "no files generated yet")

    full_path = os.path.normpath(os.path.join(job_dir, file_path))
    if not full_path.startswith(os.path.normpath(job_dir)):
        raise HTTPException(400, "invalid path")
    if not os.path.exists(full_path):
        raise HTTPException(404, "file not found")

    with open(full_path, "r", errors="replace") as f:
        content = f.read()
    return {"path": file_path, "content": content}
