import { useState, useEffect } from 'react'
import Navbar from './components/Navbar'
import RepoPanel from './components/RepoPanel'
import IssuePanel from './components/IssuePanel'
import WorkflowPanel from './components/WorkflowPanel'
import ConfigPanel from './components/ConfigPanel'
import ObsidianGraphPanel from './components/ObsidianGraphPanel'
import VectorBackground from './components/VectorBackground'
import './App.css'

const API_BASE = 'http://localhost:8787/api'

export default function App() {
  const [user, setUser] = useState(null)
  const [repos, setRepos] = useState([])
  const [selectedRepo, setSelectedRepo] = useState(null)
  const [issues, setIssues] = useState([])
  const [selectedIssue, setSelectedIssue] = useState(null)
  const [activeTab, setActiveTab] = useState('workflow')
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

  async function fetchIssues(repo) {
    setLoading(l => ({ ...l, issues: true }))
    setSelectedIssue(null)
    try {
      const [owner, name] = repo.split('/')
      const res = await fetch(`${API_BASE}/github/repos/${owner}/${name}/issues`)
      const data = await res.json()
      setIssues(data.issues || [])
    } catch { setIssues([]) }
    setLoading(l => ({ ...l, issues: false }))
  }

  function selectRepo(repo) {
    setSelectedRepo(repo)
    fetchIssues(repo.nameWithOwner)
  }

  async function startSolve() {
    if (!selectedRepo || !selectedIssue) return
    setLogs([])
    setJobStatus('running')
    setActiveTab('workflow')

    try {
      const res = await fetch(`${API_BASE}/solve`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          repo: selectedRepo.nameWithOwner,
          issue_number: selectedIssue.number,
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
        setJobStatus(prev => prev === 'running' ? 'error' : prev)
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
          <div className="tabs">
            <button className={`tab ${activeTab === 'workflow' ? 'active' : ''}`} onClick={() => setActiveTab('workflow')}>
              ⚡ Workflow
            </button>
            <button className={`tab ${activeTab === 'graph' ? 'active' : ''}`} onClick={() => setActiveTab('graph')}>
              🧠 Second Brain (Obsidian)
            </button>
            <button className={`tab ${activeTab === 'config' ? 'active' : ''}`} onClick={() => setActiveTab('config')}>
              ⚙️ Config
            </button>
          </div>

          {activeTab === 'workflow' && (
            <div className="grid-sidebar fade-in">
              <div style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>
                <RepoPanel
                  repos={repos}
                  selectedRepo={selectedRepo}
                  onSelect={selectRepo}
                  loading={loading.repos}
                />
                <IssuePanel
                  issues={issues}
                  selectedIssue={selectedIssue}
                  onSelect={setSelectedIssue}
                  loading={loading.issues}
                  selectedRepo={selectedRepo}
                />
              </div>
              <WorkflowPanel
                selectedRepo={selectedRepo}
                selectedIssue={selectedIssue}
                onSolve={startSolve}
                logs={logs}
                jobStatus={jobStatus}
              />
            </div>
          )}

          {activeTab === 'graph' && (
            <div className="fade-in">
              <ObsidianGraphPanel />
            </div>
          )}

          {activeTab === 'config' && (
            <div className="fade-in" style={{ maxWidth: 700 }}>
              <ConfigPanel config={config} onUpdate={updateConfig} />
            </div>
          )}
        </main>
      </div>
    </>
  )
}
