import { useEffect, useRef, useState } from 'react'
import PipelineRail from './components/PipelineRail.jsx'
import OutputPanel from './components/OutputPanel.jsx'
import FileExplorer from './components/FileExplorer.jsx'

const SAMPLE_REQUIREMENTS = `We need a small command-line tool for tracking personal reading habits.
Users should be able to:
- Add a book with title, author, and total pages
- Mark daily reading progress (pages read today) for a book
- See a summary of total pages read and percent complete per book
- List all books, sorted by percent complete
Data should persist between runs (a local file is fine). No web UI needed, no user accounts.`

const STATUS_LABEL = {
  queued: 'Queued',
  running_delivery: 'Running delivery pipeline (agents 1-4)…',
  running_review: 'Running parallel review (agents 5-8)…',
  done: 'Done',
  error: 'Error',
}

function App() {
  const [requirements, setRequirements] = useState(SAMPLE_REQUIREMENTS)
  const [jobId, setJobId] = useState(null)
  const [job, setJob] = useState(null)
  const [submitting, setSubmitting] = useState(false)
  const [activeTab, setActiveTab] = useState('features')
  const [rightView, setRightView] = useState('output') // 'output' | 'files'
  const pollRef = useRef(null)
  const logEndRef = useRef(null)

  async function startRun() {
    if (!requirements.trim() || submitting) return
    setSubmitting(true)
    setJob(null)
    setActiveTab('features')
    try {
      const res = await fetch('/api/jobs', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ requirements }),
      })
      if (!res.ok) {
        const err = await res.json()
        alert(err.detail || 'Failed to start job')
        setSubmitting(false)
        return
      }
      const data = await res.json()
      setJobId(data.job_id)
    } catch (e) {
      alert('Could not reach backend. Is it running on :8000?')
      setSubmitting(false)
    }
  }

  useEffect(() => {
    if (!jobId) return
    async function poll() {
      try {
        const res = await fetch(`/api/jobs/${jobId}`)
        if (!res.ok) return
        const data = await res.json()
        setJob(data)
        if (data.status === 'done' || data.status === 'error') {
          clearInterval(pollRef.current)
          setSubmitting(false)
        }
      } catch {
        // network hiccup, keep polling
      }
    }
    poll()
    pollRef.current = setInterval(poll, 2000)
    return () => clearInterval(pollRef.current)
  }, [jobId])

  useEffect(() => {
    logEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [job?.logs?.length])

  const isRunning = job && job.status !== 'done' && job.status !== 'error'

  return (
    <div className="app">
      <header className="app-header">
        <div className="brand">
          <span className="brand-mark">◆</span>
          <div>
            <div className="brand-title">CREW / SWE-TEAM</div>
            <div className="brand-sub">8 agents · Groq inference · CrewAI orchestration</div>
          </div>
        </div>
        <div className={`status-pill status-${job?.status || 'idle'}`}>
          {job ? STATUS_LABEL[job.status] || job.status : 'Idle'}
        </div>
      </header>

      <PipelineRail job={job} />

      <main className="main-grid">
        <section className="panel input-panel">
          <div className="panel-title">Requirements document</div>
          <textarea
            className="requirements-input"
            value={requirements}
            onChange={(e) => setRequirements(e.target.value)}
            placeholder="Paste your requirements document here…"
            disabled={isRunning}
          />
          <button className="run-button" onClick={startRun} disabled={isRunning || submitting}>
            {isRunning ? 'Pipeline running…' : 'Run pipeline'}
          </button>

          <div className="panel-title panel-title-spaced">Live log</div>
          <div className="log-box">
            {(job?.logs || []).map((l, i) => (
              <div className="log-line" key={i}>
                <span className="log-time">
                  {new Date(l.t * 1000).toLocaleTimeString()}
                </span>
                {l.msg}
              </div>
            ))}
            {job?.error && <div className="log-line log-error">{job.error}</div>}
            <div ref={logEndRef} />
          </div>
        </section>

        <section className="panel results-panel">
          <div className="view-switch">
            <button
              className={`view-switch-btn ${rightView === 'output' ? 'active' : ''}`}
              onClick={() => setRightView('output')}
            >
              Agent output
            </button>
            <button
              className={`view-switch-btn ${rightView === 'files' ? 'active' : ''}`}
              onClick={() => setRightView('files')}
            >
              Generated files
            </button>
          </div>
          {rightView === 'output' ? (
            <OutputPanel job={job} activeTab={activeTab} setActiveTab={setActiveTab} />
          ) : (
            <FileExplorer jobId={jobId} files={job?.result?.files} />
          )}
        </section>
      </main>
    </div>
  )
}

export default App
