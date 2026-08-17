const TABS = [
  { key: 'features', label: 'Features' },
  { key: 'architecture', label: 'Architecture' },
  { key: 'implementation', label: 'Implementation' },
  { key: 'qa', label: 'QA Report' },
  { key: 'security', label: 'Security' },
  { key: 'performance', label: 'Performance' },
  { key: 'maintainability', label: 'Maintainability' },
  { key: 'coverage', label: 'Coverage' },
  { key: 'final_report', label: 'Final Report' },
]

export default function OutputPanel({ job, activeTab, setActiveTab }) {
  const result = job?.result || {}
  const content = result[activeTab]

  return (
    <div className="output-panel">
      <div className="tabs">
        {TABS.map((t) => (
          <button
            key={t.key}
            className={`tab ${activeTab === t.key ? 'tab-active' : ''} ${result[t.key] ? 'tab-ready' : ''}`}
            onClick={() => setActiveTab(t.key)}
          >
            {t.label}
          </button>
        ))}
      </div>
      <div className="output-body">
        {content ? (
          <pre className="output-pre">{content}</pre>
        ) : (
          <div className="output-empty">
            {job ? 'Waiting on this stage…' : 'Run the pipeline to see output here.'}
          </div>
        )}
      </div>
    </div>
  )
}
