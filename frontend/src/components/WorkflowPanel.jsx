import { useState, useEffect, useRef, useMemo } from 'react'

const PIPELINE_STAGES = [
  {
    id: 'planner',
    stageNum: 'Stage 1',
    title: 'Planner',
    icon: '🧠',
    color: '#4285F4',
    classKey: 'stage-planner',
    desc: 'Repository context analysis & file discovery',
    deliverables: ['Repository AST Indexed', 'Problem Statement Analyzed', 'Target Files Identified'],
  },
  {
    id: 'coder',
    stageNum: 'Stage 2',
    title: 'Coder',
    icon: '⚡',
    color: '#FBBC04',
    classKey: 'stage-coder',
    desc: 'OmniRoute LLM patch & code generation',
    deliverables: ['Context Prompt Compiled', 'OmniRoute Patch Generated', 'Safe File Write Applied'],
  },
  {
    id: 'tester',
    stageNum: 'Stage 3',
    title: 'Tester',
    icon: '🧪',
    color: '#EA4335',
    classKey: 'stage-tester',
    desc: 'Pytest validation & auto-repair loop',
    deliverables: ['Pytest Test Suite Executed', 'Assertion Verification', 'Self-Healing Auto-Repair'],
  },
  {
    id: 'reviewer',
    stageNum: 'Stage 4',
    title: 'Reviewer & PR',
    icon: '🔀',
    color: '#34A853',
    classKey: 'stage-reviewer',
    desc: 'Diff audit & autonomous PR creation',
    deliverables: ['Git Working Diff Audited', 'Branch Pushed to Remote', 'GitHub Pull Request Opened'],
  },
]

const GRANULAR_STEPS = [
  { step: 1, label: 'Fetch Issue Metadata', stage: 'planner', icon: '📋' },
  { step: 2, label: 'Clone / Prepare Working Branch', stage: 'planner', icon: '📥' },
  { step: 3, label: 'Inspect Repo Structure', stage: 'planner', icon: '🗂️' },
  { step: 4, label: 'Analyze Problem & Plan Fix', stage: 'planner', icon: '🧠' },
  { step: 5, label: 'Read Target Source Files', stage: 'planner', icon: '📖' },
  { step: 6, label: 'Generate OmniRoute Patch', stage: 'coder', icon: '⚡' },
  { step: 7, label: 'Apply File Changes Safely', stage: 'coder', icon: '💾' },
  { step: 8, label: 'Audit Git Working Diff', stage: 'tester', icon: '🔍' },
  { step: 9, label: 'Run Test Suite & Pytest Loop', stage: 'tester', icon: '🧪' },
  { step: 10, label: 'Final Code & Quality Review', stage: 'reviewer', icon: '✅' },
  { step: 11, label: 'Create Autonomous Pull Request', stage: 'reviewer', icon: '🔀' },
]

function analyzeExecutionState(logs, jobStatus) {
  const allText = logs.map(l => l.message || '').join('\n')

  let currentGranularStep = 0
  if (allText.includes('AUTONOMOUS WORKFLOW COMPLETE') || allText.includes('AUTO_PR=false')) currentGranularStep = 11
  else if (allText.includes('10. Final') || allText.includes('Creating pull request') || allText.includes('PR Created')) currentGranularStep = 10
  else if (allText.includes('9. Starting test') || allText.includes('Running pytest') || allText.includes('Test results')) currentGranularStep = 9
  else if (allText.includes('8. Reviewing') || allText.includes('Checking git diff')) currentGranularStep = 8
  else if (allText.includes('7. Applying') || allText.includes('Applied fix')) currentGranularStep = 7
  else if (allText.includes('6. Generating') || allText.includes('Generating fix')) currentGranularStep = 6
  else if (allText.includes('5. Reading relevant') || allText.includes('Read file')) currentGranularStep = 5
  else if (allText.includes('4. Analyzing') || allText.includes('Planning fix')) currentGranularStep = 4
  else if (allText.includes('3. Reading repository') || allText.includes('Directory structure')) currentGranularStep = 3
  else if (allText.includes('2. Preparing') || allText.includes('Repository ready')) currentGranularStep = 2
  else if (allText.includes('1. Fetching') || allText.includes('Issue #')) currentGranularStep = 1

  // Active high-level stage (0: Planner, 1: Coder, 2: Tester, 3: Reviewer)
  let activeStageIndex = -1
  if (currentGranularStep >= 10) activeStageIndex = 3
  else if (currentGranularStep >= 8) activeStageIndex = 2
  else if (currentGranularStep >= 6) activeStageIndex = 1
  else if (currentGranularStep >= 1) activeStageIndex = 0

  if (jobStatus === 'completed') activeStageIndex = 3
  if (jobStatus === 'cancelled') activeStageIndex = -1

  // Auto-Repair detection
  const repairStarted =
    allText.includes('Automatic repair')
    || allText.includes('Repair attempt')
    || allText.includes('Tests failed! Triggering auto-repair')
  const repairFinished =
    allText.includes('Tests passed.')
    || allText.includes('Maximum repair attempts reached.')
    || allText.includes('AUTONOMOUS WORKFLOW COMPLETE')
  const isRepairing = jobStatus === 'running' && repairStarted && !repairFinished

  const repairMatch = allText.match(/attempt\s*(\d+)\s*\/\s*(\d+)/i) || allText.match(/repair\s*attempt\s*#?(\d+)/i)
  const repairAttempt = repairMatch ? parseInt(repairMatch[1], 10) : (isRepairing ? 1 : 0)

  // Extract PR URL if present
  const prMatch = allText.match(/https:\/\/github\.com\/[^\s]+\/pull\/\d+/)
  const prUrl = prMatch ? prMatch[0] : null

  // Extract files modified if present
  const modifiedFiles = []
  const fileMatches = allText.matchAll(/(?:Read file|Applied fix to|Editing file)\s+([^\s\n]+)/gi)
  for (const m of fileMatches) {
    if (m[1] && !modifiedFiles.includes(m[1])) {
      modifiedFiles.push(m[1])
    }
  }

  return {
    currentGranularStep,
    activeStageIndex,
    isRepairing,
    repairAttempt,
    prUrl,
    modifiedFiles,
  }
}

export default function WorkflowPanel({
  selectedRepo,
  selectedIssue,
  onSolve,
  onCancel,
  logs,
  jobStatus,
  onBackToIssues,
  onBackToRepos,
}) {
  const termRef = useRef(null)
  const [showGranular, setShowGranular] = useState(false)
  const [elapsedTime, setElapsedTime] = useState(0)
  const [copied, setCopied] = useState(false)

  const isRunning = jobStatus === 'running'
  const isDone = jobStatus === 'completed'
  const isFailed = jobStatus === 'failed' || jobStatus === 'error'
  const isCancelled = jobStatus === 'cancelled'

  const {
    currentGranularStep,
    activeStageIndex,
    isRepairing,
    repairAttempt,
    prUrl,
    modifiedFiles,
  } = useMemo(() => analyzeExecutionState(logs, jobStatus), [logs, jobStatus])

  // Timer effect
  useEffect(() => {
    if (isRunning) {
      setElapsedTime(0)
    }
    let timer = null
    if (isRunning) {
      const startTime = Date.now() - elapsedTime * 1000
      timer = setInterval(() => {
        setElapsedTime(Math.floor((Date.now() - startTime) / 1000))
      }, 1000)
    }
    return () => {
      if (timer) clearInterval(timer)
    }
  }, [isRunning])

  // Auto-scroll terminal
  useEffect(() => {
    if (termRef.current) {
      termRef.current.scrollTop = termRef.current.scrollHeight
    }
  }, [logs])

  function formatTime(seconds) {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
  }

  function handleCopyLogs() {
    const text = logs.map(l => `[${l.type || 'info'}] ${l.message}`).join('\n')
    navigator.clipboard.writeText(text)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div className="fade-in" style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>

      {/* Execution Context Header Banner */}
      <div className="card" style={{ background: 'linear-gradient(135deg, rgba(66, 133, 244, 0.08), rgba(52, 168, 83, 0.06))', borderColor: isRunning ? 'var(--g-blue)' : 'var(--border)' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 14 }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <button
                className="btn btn-secondary btn-sm"
                onClick={onBackToIssues}
                style={{ padding: '4px 10px' }}
                title="Back to Issues"
              >
                ← Change Issue
              </button>
              <h2 style={{ fontSize: 17, fontWeight: 800, margin: 0, display: 'flex', alignItems: 'center', gap: 8 }}>
                <span style={{ color: 'var(--g-blue)' }}>#{selectedIssue?.number}</span>
                <span>{selectedIssue?.title}</span>
              </h2>
            </div>
            <div style={{ margin: '8px 0 0', fontSize: 13, color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
              <span>📁 {selectedRepo?.nameWithOwner}</span>
              <span>• 👤 Author: @{selectedIssue?.author}</span>
              <span>• ⏱️ Elapsed: <strong>{formatTime(elapsedTime)}</strong></span>
            </div>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <span
              className={`status-pill ${
                isRunning
                  ? isRepairing
                    ? 'repairing'
                    : 'running'
                  : isDone
                  ? 'success'
                  : isFailed
                  ? 'failed'
                  : isCancelled
                  ? 'cancelled'
                  : 'idle'
              }`}
            >
              {isRunning
                ? isRepairing
                  ? `🔄 Auto-Repairing (Loop ${repairAttempt || 1})`
                  : `⚡ Executing (${formatTime(elapsedTime)})`
                : isDone
                ? '✅ Pipeline Succeeded'
                : isFailed
                ? '❌ Pipeline Failed'
                : isCancelled
                ? '⏹️ Job Cancelled'
                : 'Ready to Run'}
            </span>

            <button
              className="btn btn-primary"
              disabled={!selectedRepo || !selectedIssue || isRunning}
              onClick={onSolve}
              style={{ minWidth: 160 }}
            >
              {isRunning ? (
                <>
                  <div className="spinner" style={{ width: 14, height: 14, borderWidth: 1.5 }} />
                  Processing...
                </>
              ) : isDone ? (
                <>🔄 Re-run Pipeline</>
              ) : (
                <>🚀 Launch Pipeline</>
              )}
            </button>

            {isRunning && onCancel && (
              <button
                className="btn btn-danger btn-sm"
                onClick={onCancel}
                style={{ minWidth: 120 }}
              >
                ⏹️ Stop Job
              </button>
            )}
          </div>
        </div>

        {isRunning && (
          <div className="loading-bar" style={{ marginTop: 16 }}>
            <div className="loading-bar-fill" />
          </div>
        )}
      </div>

      {/* Self-Healing Auto-Repair Loop Alert Banner */}
      {isRepairing && (
        <div className="auto-repair-banner fade-in">
          <div className="repair-banner-left">
            <div className="repair-spinner-icon" />
            <div>
              <div className="repair-title">Self-Healing Auto-Repair Loop Active</div>
              <div className="repair-subtitle">
                The test run reported a failure. Isabelle is analyzing the current failure output and preparing the next repair attempt.
              </div>
            </div>
          </div>
          <div className="repair-badge">
            Repair Attempt #{repairAttempt > 0 ? repairAttempt : 1}
          </div>
        </div>
      )}

      {/* Pull Request Success Alert Card */}
      {prUrl && (
        <div
          className="card fade-in"
          style={{
            background: 'linear-gradient(135deg, rgba(52, 168, 83, 0.14), rgba(66, 133, 244, 0.08))',
            borderColor: 'var(--g-green)',
            boxShadow: '0 0 24px var(--g-green-glow)',
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 14 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
              <span style={{ fontSize: 32 }}>🎉</span>
              <div>
                <div style={{ fontSize: 16, fontWeight: 800, color: '#fff' }}>Autonomous Pull Request Created!</div>
                <div style={{ fontSize: 13, color: 'var(--text-secondary)', marginTop: 2 }}>
                  All tests passed with zero regressions. Changes have been committed and pushed to a new branch.
                </div>
              </div>
            </div>
            <a
              href={prUrl}
              target="_blank"
              rel="noreferrer"
              className="btn btn-success"
              style={{ textDecoration: 'none', padding: '10px 20px', fontSize: 13 }}
            >
              🔗 Open PR on GitHub ↗
            </a>
          </div>
        </div>
      )}

      {/* 4-Stage Google Quad-Color Stepper Header */}
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
          <div className="card-title">
            <span className="icon">🔄</span> Autonomous 4-Stage Pipeline Orchestration
          </div>
          <button
            className="btn btn-ghost btn-sm"
            onClick={() => setShowGranular(!showGranular)}
          >
            {showGranular ? 'Hide 11-Step Breakdown' : 'Show 11-Step Breakdown'}
          </button>
        </div>

        {/* Stepper bar */}
        <div className="pipeline-stepper">
          {PIPELINE_STAGES.map((stage, idx) => {
            const isCompleted = isDone || (activeStageIndex > idx)
            const isActive = isRunning && activeStageIndex === idx
            const isCancelled = jobStatus === 'cancelled'

            let nodeClass = `pipeline-step-node ${stage.classKey}`
            if (isActive) nodeClass += ' active'
            if (isCompleted) nodeClass += ' completed'
            if (isCancelled) nodeClass += ' cancelled'

            return (
              <div key={stage.id} className={nodeClass}>
                <div className="step-stage-header">
                  <span className="step-stage-num">{stage.stageNum}</span>
                  <div className="step-status-icon">
                    {isCompleted ? '✓' : isActive ? '⏳' : idx + 1}
                  </div>
                </div>
                <div className="step-title">
                  <span>{stage.icon}</span> {stage.title}
                </div>
                <div className="step-desc">{stage.desc}</div>
              </div>
            )
          })}
        </div>

        {/* Detailed 11-Step Accordion View */}
        {showGranular && (
          <div className="fade-in" style={{ marginTop: 18, paddingTop: 16, borderTop: '1px solid var(--border)' }}>
            <div style={{ fontSize: 11, fontWeight: 700, color: 'var(--text-muted)', marginBottom: 10, textTransform: 'uppercase', letterSpacing: '0.06em' }}>
              Granular Step Progress
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 8 }}>
              {GRANULAR_STEPS.map(s => {
                const isStepDone = isDone || s.step < currentGranularStep
                const isStepActive = isRunning && s.step === currentGranularStep
                return (
                  <div
                    key={s.step}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: 8,
                      padding: '8px 10px',
                      background: isStepActive ? 'var(--g-blue-dim)' : 'var(--surface)',
                      border: `1px solid ${isStepActive ? 'var(--g-blue)' : 'var(--border)'}`,
                      borderRadius: 6,
                      fontSize: 12,
                    }}
                  >
                    <span style={{ fontSize: 11, fontWeight: 700, color: isStepDone ? 'var(--g-green)' : 'var(--text-muted)' }}>
                      {isStepDone ? '✓' : `#${s.step}`}
                    </span>
                    <span style={{ color: isStepActive ? 'var(--text-primary)' : 'var(--text-secondary)' }}>
                      {s.icon} {s.label}
                    </span>
                  </div>
                )
              })}
            </div>
          </div>
        )}
      </div>

      {/* Progressive Stage Disclosure Cards: Reveals deliverables sequentially as each completes */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: 16 }}>
        {PIPELINE_STAGES.map((stage, idx) => {
          const isCompleted = isDone || (activeStageIndex > idx)
          const isActive = isRunning && activeStageIndex === idx
          const isPending = !isCompleted && !isActive

          return (
            <div
              key={stage.id}
              className="card"
              style={{
                borderLeft: `4px solid ${stage.color}`,
                opacity: isPending ? 0.6 : 1,
                background: isActive ? 'var(--surface)' : undefined,
                transition: 'all 0.3s ease',
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                  <span style={{ fontSize: 18 }}>{stage.icon}</span>
                  <span style={{ fontSize: 14, fontWeight: 700, color: stage.color }}>
                    {stage.stageNum}: {stage.title}
                  </span>
                </div>
                <span
                  style={{
                    fontSize: 11,
                    fontWeight: 700,
                    padding: '2px 8px',
                    borderRadius: 12,
                    background: isCompleted ? 'rgba(52, 168, 83, 0.15)' : isActive ? 'rgba(66, 133, 244, 0.15)' : 'rgba(255, 255, 255, 0.05)',
                    color: isCompleted ? 'var(--g-green)' : isActive ? 'var(--g-blue)' : 'var(--text-muted)',
                  }}
                >
                  {isCompleted ? '✓ Completed' : isActive ? '⏳ In Progress' : 'Pending'}
                </span>
              </div>

              <p style={{ fontSize: 12, color: 'var(--text-muted)', margin: '0 0 10px' }}>
                {stage.desc}
              </p>

              {/* Deliverables Checklist */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: 4, marginTop: 8 }}>
                {stage.deliverables.map((item, dIdx) => {
                  const itemDone = isCompleted || (isActive && dIdx === 0)
                  return (
                    <div key={dIdx} style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 11 }}>
                      <span style={{ color: itemDone ? 'var(--g-green)' : 'var(--text-muted)' }}>
                        {itemDone ? '●' : '○'}
                      </span>
                      <span style={{ color: itemDone ? 'var(--text-primary)' : 'var(--text-muted)' }}>
                        {item}
                      </span>
                    </div>
                  )
                })}
              </div>

              {/* Stage-specific dynamic badges */}
              {stage.id === 'coder' && modifiedFiles.length > 0 && isCompleted && (
                <div style={{ marginTop: 10, padding: 6, background: 'var(--surface-hover)', borderRadius: 4, fontSize: 11 }}>
                  <span style={{ color: 'var(--g-yellow)', fontWeight: 600 }}>Modified:</span>{' '}
                  <span style={{ fontFamily: "'JetBrains Mono', monospace" }}>{modifiedFiles.slice(0, 2).join(', ')}</span>
                </div>
              )}

              {stage.id === 'tester' && isRepairing && (
                <div style={{ marginTop: 10, padding: 6, background: 'rgba(234, 67, 53, 0.1)', borderRadius: 4, fontSize: 11, color: 'var(--g-red)', fontWeight: 600 }}>
                  ⚠️ Loop #{repairAttempt || 1}: Auto-repairing test failure
                </div>
              )}
            </div>
          )
        })}
      </div>

      {/* Live Terminal Stream */}
      <div className="terminal fade-in">
        <div className="terminal-header">
          <div className="terminal-dots">
            <div className="terminal-dot red" />
            <div className="terminal-dot yellow" />
            <div className="terminal-dot green" />
            <span className="terminal-title" style={{ marginLeft: 8 }}>
              isabelle-agent-stream ({logs.length} events logged)
            </span>
          </div>
          <div className="terminal-actions">
            <button className="terminal-btn" onClick={handleCopyLogs}>
              {copied ? '✓ Copied' : '📋 Copy Logs'}
            </button>
          </div>
        </div>

        <div className="terminal-body" ref={termRef} style={{ maxHeight: 380 }}>
          {logs.length === 0 ? (
            <div style={{ color: 'var(--text-muted)', fontStyle: 'italic', padding: 10 }}>
              {isRunning ? 'Initiating stream connection...' : 'Click "Launch Pipeline" above to begin streaming real-time execution logs.'}
            </div>
          ) : (
            logs.map((log, i) => (
              <div key={i} className={`log-line ${log.type || 'info'}`}>
                <span className="prefix">{'>'}</span>
                <span className="msg">{log.message}</span>
              </div>
            ))
          )}
          {isRunning && (
            <div className="log-line action">
              <span className="prefix">{'>'}</span>
              <span className="msg" style={{ opacity: 0.7, animation: 'pulse 1s infinite' }}>▊</span>
            </div>
          )}
        </div>
      </div>

    </div>
  )
}
