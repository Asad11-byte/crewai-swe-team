# CrewAI SWE Team — Prototype

An 8-agent (+1 synthesis) software engineering crew built with **CrewAI**, running on
**Groq** inference, with a **FastAPI** backend and a **React (Vite)** frontend.

```
Requirements text
      │
[1] Requirements Analyst  ──►  feature list
      │
[2] Software Architect    ──►  architecture doc
      │
[3] Software Engineer     ──►  real code files on disk
      │
[4] QA Engineer           ──►  writes + RUNS pytest, reports real results
      │
      ├── [5] Security Reviewer        ─┐
      ├── [6] Performance Reviewer     ─┤  run in parallel (async_execution)
      ├── [7] Maintainability Reviewer ─┤
      ├── [8] Test Coverage Reviewer   ─┘
      │
[Tech Lead] Synthesis ──► final prioritized report
```

Agents 1→4 run as a **sequential Crew** (`Process.sequential`), each task's output
feeding the next via `context=[...]`. Agents 5→8 run as **parallel tasks**
(`async_execution=True`) against the same codebase, then a synthesis task merges
their findings.

## 1. Backend setup

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# edit .env and paste your Groq API key:
#   GROQ_API_KEY=gsk_...
#   GROQ_MODEL=groq/llama-3.3-70b-versatile

uvicorn main:app --reload --port 8000
```

Backend runs at `http://localhost:8000`.

Each run gets its own working directory at `backend/job_data/<job_id>/project/` —
that's where the Developer agent writes code and the QA agent writes/runs tests.

## 2. Frontend setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173` and proxies `/api/*` to the backend
(see `vite.config.js`), so start the backend first.

## 3. Using it

1. Open `http://localhost:5173`.
2. Paste (or use the pre-filled sample) requirements text.
3. Click **Run pipeline**. Watch the pipeline rail light up stage by stage.
4. Use the **Agent output** tabs to read each agent's raw output, or switch to
   **Generated files** to browse and read the actual code/tests the Developer
   and QA agents wrote to disk.

Runs are **synchronous per-job but non-blocking for the API**: each job runs in a
background thread; the frontend polls `GET /api/jobs/{id}` every 2s.

## 4. Things worth experimenting with next

- Swap `Process.sequential` for `Process.hierarchical` on the review crew and
  give it a manager LLM — compare how it delegates vs. the explicit async fan-out.
- Add `human_input=True` to the architecture task to pause for approval mid-pipeline.
- Add a `Task.guardrail` on the QA task to force a retry loop if tests fail,
  before handing off to reviewers.
- Try different Groq models per agent (fast/cheap model for extraction, a
  stronger model for the architect/reviewers) — just pass a different `llm=`
  string per `Agent(...)` in `backend/app/agents.py`.
- Swap the in-memory job store (`backend/app/jobs.py`) for Redis if you want
  jobs to survive a backend restart.

## 5. Project layout

```
backend/
  main.py              FastAPI app (routes)
  app/
    config.py          Groq API key / model loading
    models.py           Pydantic schemas (FeatureList, Finding, ...)
    jobs.py             In-memory job store
    tools.py            Custom shell-command tool (scoped per job dir)
    agents.py           All 9 Agent() definitions
    tasks.py             All Task() definitions (delivery + review)
    crew_runner.py      Orchestrates both Crews, updates job status/logs
  job_data/             Per-job generated code (gitignored contents)
frontend/
  src/
    App.jsx             Main UI: input, polling, layout
    components/
      PipelineRail.jsx   Live agent-status visualization
      OutputPanel.jsx    Tabbed raw agent output viewer
      FileExplorer.jsx   Browse/preview generated files
    App.css              Styling
```
