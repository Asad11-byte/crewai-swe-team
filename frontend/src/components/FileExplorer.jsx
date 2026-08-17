import { useState } from 'react'

export default function FileExplorer({ jobId, files }) {
  const [selected, setSelected] = useState(null)
  const [content, setContent] = useState('')
  const [loading, setLoading] = useState(false)

  async function openFile(path) {
    setSelected(path)
    setLoading(true)
    try {
      const res = await fetch(`/api/jobs/${jobId}/files/${path}`)
      const data = await res.json()
      setContent(data.content || '')
    } catch {
      setContent('Could not load file.')
    } finally {
      setLoading(false)
    }
  }

  if (!files || files.length === 0) {
    return <div className="output-empty">No files generated yet.</div>
  }

  return (
    <div className="file-explorer">
      <div className="file-list">
        {files.map((f) => (
          <button
            key={f}
            className={`file-item ${selected === f ? 'file-item-active' : ''}`}
            onClick={() => openFile(f)}
          >
            {f}
          </button>
        ))}
      </div>
      <div className="file-preview">
        {loading && <div className="output-empty">Loading…</div>}
        {!loading && selected && <pre className="output-pre">{content}</pre>}
        {!loading && !selected && <div className="output-empty">Select a file to preview.</div>}
      </div>
    </div>
  )
}
