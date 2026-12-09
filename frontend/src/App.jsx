import { useState, useEffect } from 'react'
import Navbar from './components/Navbar'
import RepoPanel from './components/RepoPanel'
import IssuePanel from './components/IssuePanel'
import WorkflowPanel from './components/WorkflowPanel'
import ConfigPanel from './components/ConfigPanel'
import ObsidianGraphPanel from './components/ObsidianGraphPanel'
import VectorBackground from './components/VectorBackground'
import './App.css'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8787/api'

export default function App() {
  const [user, setUser] = useState(null)
  const [repos, setRepos] = useState([])
  const [selectedRepo, setSelectedRepo] = useState(null)
  const [issues, setIssues] = useState([])
  const [selectedIssue, setSelectedIssue] = useState(null)
  const [activeTab, setActiveTab] = useState('workflow')
  const [wizardStep, setWizardStep] = useState('repos') // 'repos' | 'issues' | 'execution'
  const [config, setConfig] = useState(null)
  const [loading, setLoading] = useState({ user: true, repos: false, issues: false })
  const [job, setJob] = useState(null)
  const [logs, setLogs] = useState([])
  const [jobStatus, setJobStatus] = useState(null)
  const [connected, setConnected] = useState(false)

  useEffect(() => {
    fetchUser()
    fetchConfig()
  }, [])

  async function fetchUser() {
    try {
      const res = await fetch(`${API_BASE}/github/user`)
      const data = await res.json()
      setUser(data)
      setConnected(true)
      if (data.authenticated) fetchRepos()
    } catch {
      setConnected(false)
    } finally {
      setLoading(l => ({ ...l, user: false }))
    }
  }

  async function fetchConfig() {
    try {
      const res = await fetch(`${API_BASE}/config`)
      setConfig(await res.json())
    } catch { /* ignore */ }
  }

  async function fetchRepos() {
    setLoading(l => ({ ...l, repos: true }))
    try {
      const res = await fetch(`${API_BASE}/github/repos`)
      const data = await res.json()
      setRepos(data.repos || [])
    } catch { /* ignore */ }
    setLoading(l => ({ ...l, repos: false }))
  }

  async function fetchIssues(repoNameWithOwner) {
    setLoading(l => ({ ...l, issues: true }))
    setSelectedIssue(null)
    try {
      const [owner, name] = repoNameWithOwner.split('/')
      const res = await fetch(`${API_BASE}/github/repos/${owner}/${name}/issues`)
      const data = await res.json()
      setIssues(data.issues || [])
    } catch {
      setIssues([])
    }
    setLoading(l => ({ ...l, issues: false }))
  }

  function handleSelectRepo(repo) {
    setSelectedRepo(repo)
    fetchIssues(repo.nameWithOwner)
    setWizardStep('issues')
  }

  function handleSelectIssue(issue) {
    setSelectedIssue(issue)
  }

  function handleLaunchFromIssue(issue) {
    setSelectedIssue(issue)
    setWizardStep('execution')
    startSolve(selectedRepo, issue)
  }

  async function handleCancel() {
    if (!job) return
    try {
      await fetch(`${API_BASE}/solve/${encodeURIComponent(job.job_id)}/cancel`, {
        method: 'POST',
      })
      setLogs(prev => [...prev, { message: '🛑 Cancellation requested by user.', type: 'warning' }])
    } catch { /* ignore */ }
  }

  async function startSolve(repoToUse = selectedRepo, issueToUse = selectedIssue) {
    if (!repoToUse || !issueToUse) return
    setLogs([])
    setJobStatus('running')
    setWizardStep('execution')
    setActiveTab('workflow')

    try {
      const res = await fetch(`${API_BASE}/solve`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          repo: repoToUse.nameWithOwner,
          issue_number: issueToUse.number,
        }),
      })
      const data = await res.json()
      setJob(data)

      const jobId = encodeURIComponent(data.job_id)
      const evtSource = new EventSource(`${API_BASE}/solve/${jobId}/stream`)

      evtSource.onmessage = (e) => {
        try {
          const log = JSON.parse(e.data)
          if (log.type === 'heartbeat') return
          if (log.type === 'final') {
            setJobStatus(log.status)
            if (log.status === 'cancelled') {
              setLogs(prev => [...prev, { message: '🛑 Job stopped by user. No changes were pushed.', type: 'warning' }])
            }
            evtSource.close()
            return
          }
          if (log.message) {
            setLogs(prev => [...prev, log])
          }
        } catch { /* ignore */ }
      }

      evtSource.onerror = () => {
        evtSource.close()
        setJobStatus(prev => (prev === 'running' ? 'error' : prev))
      }
    } catch (err) {
      setJobStatus('error')
      setLogs(prev => [...prev, { message: `Connection error: ${err.message}`, type: 'error' }])
    }
  }

  async function updateConfig(newConfig) {
    try {
      await fetch(`${API_BASE}/config`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newConfig),
      })
      fetchConfig()
    } catch { /* ignore */ }
  }

  return (
    <>
      <VectorBackground />
      <div className="app-layout">
        <Navbar user={user} connected={connected} />
        <main className="main-content">

          {/* Navigation Bar: Top-level Tabs */}
          <div className="tabs">
            <button
              className={`tab ${activeTab === 'workflow' ? 'active' : ''}`}
              onClick={() => setActiveTab('workflow')}
            >
              ⚡ Autonomous Workflow
            </button>
            <button
              className={`tab ${activeTab === 'graph' ? 'active' : ''}`}
              onClick={() => setActiveTab('graph')}
            >
              🧠 Second Brain (Obsidian)
            </button>
            <button
              className={`tab ${activeTab === 'config' ? 'active' : ''}`}
              onClick={() => setActiveTab('config')}
            >
              ⚙️ Configuration
            </button>
          </div>

          {/* Tab 1: Progressive 3-Step Wizard for Autonomous Pipeline */}
          {activeTab === 'workflow' && (
            <div className="fade-in">

              {/* Wizard Breadcrumbs Navigation Bar */}
              <div className="wizard-bar">
                <div className="wizard-breadcrumbs">
                  <div
                    className={`wizard-crumb ${wizardStep === 'repos' ? 'active' : ''}`}
                    onClick={() => setWizardStep('repos')}
                  >
                    <span>📂</span>
                    <span>1. Select Repository</span>
                  </div>

                  <span className="wizard-separator">›</span>

                  <div
                    className={`wizard-crumb ${wizardStep === 'issues' ? 'active' : ''} ${!selectedRepo ? 'disabled' : ''}`}
                    onClick={() => {
                      if (selectedRepo) setWizardStep('issues')
                    }}
                    style={{ opacity: selectedRepo ? 1 : 0.45, cursor: selectedRepo ? 'pointer' : 'not-allowed' }}
                  >
                    <span>🎯</span>
                    <span>2. Select Issue</span>
                    {selectedRepo && (
                      <span style={{ fontSize: 11, color: 'var(--g-blue)', fontWeight: 700 }}>
                        ({selectedRepo.nameWithOwner.split('/')[1] || selectedRepo.nameWithOwner})
                      </span>
                    )}
                  </div>

                  <span className="wizard-separator">›</span>

                  <div
                    className={`wizard-crumb ${wizardStep === 'execution' ? 'active' : ''} ${!selectedIssue ? 'disabled' : ''}`}
                    onClick={() => {
                      if (selectedIssue) setWizardStep('execution')
                    }}
                    style={{ opacity: selectedIssue ? 1 : 0.45, cursor: selectedIssue ? 'pointer' : 'not-allowed' }}
                  >
                    <span>🚀</span>
                    <span>3. Execution & PR</span>
                    {selectedIssue && (
                      <span style={{ fontSize: 11, color: 'var(--g-green)', fontWeight: 700 }}>
                        (#{selectedIssue.number})
                      </span>
                    )}
                  </div>
                </div>

                {/* Quick Switch / Reset helper */}
                {selectedRepo && (
                  <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
                    <button
                      className="btn btn-ghost btn-sm"
                      onClick={() => {
                        setSelectedRepo(null)
                        setSelectedIssue(null)
                        setWizardStep('repos')
                      }}
                      title="Switch Repository"
                    >
                      🔄 Reset Selection
                    </button>
                  </div>
                )}
              </div>

              {/* Step 1: Repositories Hub */}
              {wizardStep === 'repos' && (
                <RepoPanel
                  repos={repos}
                  selectedRepo={selectedRepo}
                  onSelect={handleSelectRepo}
                  loading={loading.repos}
                  onRefresh={fetchRepos}
                />
              )}

              {/* Step 2: Open Issues Browser & Problem Preview */}
              {wizardStep === 'issues' && (
                <IssuePanel
                  issues={issues}
                  selectedIssue={selectedIssue}
                  onSelect={handleSelectIssue}
                  onLaunch={handleLaunchFromIssue}
                  loading={loading.issues}
                  selectedRepo={selectedRepo}
                  onBackToRepos={() => setWizardStep('repos')}
                  onRefresh={() => selectedRepo && fetchIssues(selectedRepo.nameWithOwner)}
                />
              )}

              {/* Step 3: Progressive 4-Stage Execution & Pull Request */}
              {wizardStep === 'execution' && (
                <WorkflowPanel
                  selectedRepo={selectedRepo}
                  selectedIssue={selectedIssue}
                  onSolve={() => startSolve(selectedRepo, selectedIssue)}
                  onCancel={handleCancel}
                  logs={logs}
                  jobStatus={jobStatus}
                  onBackToIssues={() => setWizardStep('issues')}
                  onBackToRepos={() => setWizardStep('repos')}
                />
              )}

            </div>
          )}

          {/* Tab 2: Obsidian Second Brain Graph */}
          {activeTab === 'graph' && (
            <div className="fade-in">
              <ObsidianGraphPanel />
            </div>
          )}

          {/* Tab 3: Configuration Settings */}
          {activeTab === 'config' && (
            <div className="fade-in" style={{ maxWidth: 740, margin: '0 auto' }}>
              <ConfigPanel config={config} onUpdate={updateConfig} />
            </div>
          )}

        </main>
      </div>
    </>
  )
}
