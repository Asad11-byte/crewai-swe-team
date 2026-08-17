const DELIVERY = [
  { key: 'features', label: 'Requirements\nAnalyst', num: '01' },
  { key: 'architecture', label: 'Architect', num: '02' },
  { key: 'implementation', label: 'Engineer', num: '03' },
  { key: 'qa', label: 'QA\nEngineer', num: '04' },
]

const REVIEW = [
  { key: 'security', label: 'Security', num: '05' },
  { key: 'performance', label: 'Performance', num: '06' },
  { key: 'maintainability', label: 'Maintainability', num: '07' },
  { key: 'coverage', label: 'Coverage', num: '08' },
]

function nodeState(job, resultKey, status, aheadOf) {
  if (!job) return 'idle'
  if (job.result && job.result[resultKey]) return 'done'
  if (job.status === 'error') return 'idle'
  if (job.status === status) return 'active'
  if (aheadOf.includes(job.status)) return 'active'
  return 'idle'
}

export default function PipelineRail({ job }) {
  const deliveryActiveStatuses = ['running_delivery']
  const reviewActiveStatuses = ['running_review']

  return (
    <div className="rail">
      <div className="rail-row">
        <span className="rail-row-label">DELIVERY</span>
        <div className="rail-track">
          {DELIVERY.map((n, i) => (
            <div className="rail-node-wrap" key={n.key}>
              <div
                className={`rail-node ${nodeState(job, n.key, 'running_delivery', deliveryActiveStatuses)}`}
              >
                <span className="rail-num">{n.num}</span>
                <span className="rail-label">
                  {n.label.split('\n').map((l) => (
                    <span key={l} className="rail-label-line">{l}</span>
                  ))}
                </span>
              </div>
              {i < DELIVERY.length - 1 && <div className="rail-wire" />}
            </div>
          ))}
        </div>
      </div>

      <div className="rail-row">
        <span className="rail-row-label">REVIEW · PARALLEL</span>
        <div className="rail-track rail-track-fan">
          {REVIEW.map((n) => (
            <div className="rail-node-wrap" key={n.key}>
              <div
                className={`rail-node ${nodeState(job, n.key, 'running_review', reviewActiveStatuses)}`}
              >
                <span className="rail-num">{n.num}</span>
                <span className="rail-label">
                  <span className="rail-label-line">{n.label}</span>
                </span>
              </div>
            </div>
          ))}
          <div className="rail-node-wrap">
            <div className={`rail-node ${nodeState(job, 'final_report', 'running_review', reviewActiveStatuses)}`}>
              <span className="rail-num">→</span>
              <span className="rail-label">
                <span className="rail-label-line">Tech Lead</span>
                <span className="rail-label-line">Synthesis</span>
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
