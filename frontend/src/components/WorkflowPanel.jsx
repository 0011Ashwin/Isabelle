import { useEffect, useRef } from 'react'

const WORKFLOW_STEPS = [
  { label: 'Fetch Issue', icon: '📋' },
  { label: 'Prepare Repository', icon: '📥' },
  { label: 'Read Structure', icon: '🗂️' },
  { label: 'Analyze & Plan', icon: '🧠' },
  { label: 'Read Files', icon: '📖' },
  { label: 'Generate Fix', icon: '⚡' },
  { label: 'Apply Changes', icon: '💾' },
  { label: 'Review Changes', icon: '🔍' },
  { label: 'Test & Repair', icon: '🧪' },
  { label: 'Final Review', icon: '✅' },
  { label: 'Create PR', icon: '🔀' },
]

function getActiveStep(logs) {
  const text = logs.map(l => l.message).join('\n')
  if (text.includes('AUTONOMOUS WORKFLOW COMPLETE') || text.includes('AUTO_PR=false')) return 11
  if (text.includes('10. Final')) return 10
  if (text.includes('9. Starting test')) return 9
  if (text.includes('8. Reviewing')) return 8
  if (text.includes('7. Applying')) return 7
  if (text.includes('6. Generating')) return 6
  if (text.includes('5. Reading relevant')) return 5
  if (text.includes('4. Analyzing')) return 4
  if (text.includes('3. Reading repository')) return 3
  if (text.includes('2. Preparing')) return 2
  if (text.includes('1. Fetching')) return 1
  return 0
}

export default function WorkflowPanel({ selectedRepo, selectedIssue, onSolve, logs, jobStatus }) {
  const termRef = useRef(null)
  const activeStep = getActiveStep(logs)
  const isRunning = jobStatus === 'running'
  const isDone = jobStatus === 'completed'
  const isFailed = jobStatus === 'failed' || jobStatus === 'error'

  useEffect(() => {
    if (termRef.current) {
      termRef.current.scrollTop = termRef.current.scrollHeight
    }
  }, [logs])

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>
      {/* Action Bar */}
      <div className="card">
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 16, flexWrap: 'wrap' }}>
          <div>
            <h3 style={{ fontSize: 16, fontWeight: 700, marginBottom: 4 }}>
              {selectedRepo && selectedIssue
                ? `Solve #${selectedIssue.number}: ${selectedIssue.title}`
                : 'Select a repo and issue to begin'
              }
            </h3>
            {selectedRepo && (
              <span style={{ fontSize: 12, color: 'var(--text-muted)' }}>
                {selectedRepo.nameWithOwner}
              </span>
            )}
          </div>
          <button
            className="btn btn-primary"
            disabled={!selectedRepo || !selectedIssue || isRunning}
            onClick={onSolve}
          >
            {isRunning ? (
              <><div className="spinner" style={{ width: 14, height: 14, borderWidth: 1.5 }} /> Running...</>
            ) : (
              <>🚀 Solve Issue</>
            )}
          </button>
        </div>

        {isRunning && (
          <div className="loading-bar" style={{ marginTop: 16 }}>
            <div className="loading-bar-fill" />
          </div>
        )}
      </div>

      {/* Issue Preview */}
      {selectedIssue?.body && (
        <div className="card fade-in">
          <div className="card-header">
            <div className="card-title"><span className="icon">📝</span> Issue Details</div>
          </div>
          <div className="issue-body">{selectedIssue.body}</div>
        </div>
      )}

      {/* Workflow Steps + Terminal side by side on larger screens */}
      {logs.length > 0 && (
        <div className="grid-2 fade-in">
          {/* Steps */}
          <div className="card">
            <div className="card-header">
              <div className="card-title"><span className="icon">🔄</span> Pipeline</div>
              {isDone && <span style={{ fontSize: 12, color: 'var(--success)', fontWeight: 600 }}>✅ Complete</span>}
              {isFailed && <span style={{ fontSize: 12, color: 'var(--danger)', fontWeight: 600 }}>❌ Failed</span>}
            </div>
            <div className="steps">
              {WORKFLOW_STEPS.map((step, i) => {
                const stepNum = i + 1
                let cls = 'step'
                if (isDone || stepNum < activeStep) cls += ' completed'
                else if (stepNum === activeStep && isRunning) cls += ' active'
                else if (isFailed && stepNum === activeStep) cls += ' failed'
                return (
                  <div key={i} className={cls}>
                    <div className="step-number">
                      {(isDone || stepNum < activeStep) ? '✓' : stepNum}
                    </div>
                    <span className="step-label">{step.icon} {step.label}</span>
                  </div>
                )
              })}
            </div>
          </div>

          {/* Terminal */}
          <div className="terminal">
            <div className="terminal-header">
              <div className="terminal-dot red" />
              <div className="terminal-dot yellow" />
              <div className="terminal-dot green" />
              <span className="terminal-title">agent output</span>
            </div>
            <div className="terminal-body" ref={termRef}>
              {logs.map((log, i) => (
                <div key={i} className={`log-line ${log.type}`}>
                  <span className="prefix">{'>'}</span>
                  <span className="msg">{log.message}</span>
                </div>
              ))}
              {isRunning && (
                <div className="log-line action">
                  <span className="prefix">{'>'}</span>
                  <span className="msg" style={{ opacity: 0.5 }}>▊</span>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Empty state when no job */}
      {logs.length === 0 && !isRunning && (
        <div className="card">
          <div className="empty-state">
            <div className="icon">🤖</div>
            <h3>Ready to Solve</h3>
            <p>Select a repository and issue, then click "Solve Issue" to start the autonomous coding workflow</p>
          </div>
        </div>
      )}
    </div>
  )
}
