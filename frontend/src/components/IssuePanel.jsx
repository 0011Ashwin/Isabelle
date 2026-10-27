import { useState, useMemo } from 'react'

export default function IssuePanel({
  issues,
  selectedIssue,
  onSelect,
  onLaunch,
  loading,
  selectedRepo,
  onBackToRepos,
  onRefresh,
}) {
  const [search, setSearch] = useState('')
  const [selectedLabel, setSelectedLabel] = useState('all')

  // Extract unique labels
  const allLabels = useMemo(() => {
    const set = new Set()
    issues.forEach(i => {
      if (i.labels && Array.isArray(i.labels)) {
        i.labels.forEach(l => set.add(l))
      }
    })
    return Array.from(set)
  }, [issues])

  const filteredIssues = useMemo(() => {
    return issues.filter(issue => {
      const q = search.toLowerCase()
      const matchesSearch =
        !search.trim() ||
        issue.title.toLowerCase().includes(q) ||
        String(issue.number).includes(q) ||
        (issue.author && issue.author.toLowerCase().includes(q)) ||
        (issue.labels && issue.labels.some(l => l.toLowerCase().includes(q)))

      const matchesLabel =
        selectedLabel === 'all' ||
        (issue.labels && issue.labels.includes(selectedLabel))

      return matchesSearch && matchesLabel
    })
  }, [issues, search, selectedLabel])

  if (!selectedRepo) {
    return (
      <div className="card empty-state" style={{ padding: '60px 20px', textAlign: 'center' }}>
        <div style={{ fontSize: 44, marginBottom: 12 }}>👈</div>
        <h3>No Repository Selected</h3>
        <p style={{ color: 'var(--text-muted)', fontSize: 13, marginTop: 4 }}>
          Please go back to the repository list to select a repository.
        </p>
        <button className="btn btn-primary" onClick={onBackToRepos} style={{ marginTop: 16 }}>
          Browse Repositories
        </button>
      </div>
    )
  }

  return (
    <div className="fade-in" style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>

      {/* Selected Repository Header Banner */}
      <div className="card" style={{ background: 'linear-gradient(135deg, rgba(66, 133, 244, 0.08), rgba(251, 188, 4, 0.05))' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 14 }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <button
                className="btn btn-secondary btn-sm"
                onClick={onBackToRepos}
                style={{ padding: '4px 10px' }}
                title="Back to Repositories"
              >
                ← Repos
              </button>
              <h2 style={{ fontSize: 17, fontWeight: 800, margin: 0, display: 'flex', alignItems: 'center', gap: 8 }}>
                <span>📁</span>
                <span>{selectedRepo.nameWithOwner}</span>
              </h2>
              <span className={`list-item-badge ${selectedRepo.isPrivate ? 'badge-private' : 'badge-public'}`}>
                {selectedRepo.isPrivate ? '🔒 Private' : '🌐 Public'}
              </span>
            </div>
            <p style={{ margin: '8px 0 0', fontSize: 13, color: 'var(--text-secondary)' }}>
              {selectedRepo.description || 'Repository open for autonomous issue resolution.'}
            </p>
          </div>

          <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
            {onRefresh && (
              <button className="btn btn-secondary btn-sm" onClick={onRefresh} disabled={loading}>
                {loading ? 'Refreshing...' : '🔄 Refresh Issues'}
              </button>
            )}
            <div style={{ padding: '6px 14px', background: 'var(--surface)', borderRadius: 20, border: '1px solid var(--border)', fontSize: 12, fontWeight: 600 }}>
              <span style={{ color: 'var(--g-blue)' }}>{issues.length}</span> Open Issues
            </div>
          </div>
        </div>
      </div>

      {/* Search and Label Filters */}
      <div className="card" style={{ padding: '14px 18px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 14, flexWrap: 'wrap' }}>
          <div style={{ display: 'flex', flex: 1, minWidth: 240, gap: 10, alignItems: 'center' }}>
            <span style={{ color: 'var(--text-muted)', fontSize: 14 }}>🔍</span>
            <input
              className="input input-sm"
              type="text"
              placeholder="Filter issues by #number, title, author, or keyword..."
              value={search}
              onChange={e => setSearch(e.target.value)}
              style={{ fontSize: 13, flex: 1 }}
            />
          </div>

          {allLabels.length > 0 && (
            <div style={{ display: 'flex', gap: 6, alignItems: 'center', flexWrap: 'wrap' }}>
              <span style={{ fontSize: 11, color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase' }}>Label:</span>
              <select
                style={{ padding: '4px 10px', fontSize: 12, borderRadius: 4, width: 'auto' }}
                value={selectedLabel}
                onChange={e => setSelectedLabel(e.target.value)}
              >
                <option value="all">All Labels ({issues.length})</option>
                {allLabels.map(l => (
                  <option key={l} value={l}>{l}</option>
                ))}
              </select>
            </div>
          )}
        </div>
      </div>

      {/* Loading State */}
      {loading && (
        <div className="card" style={{ textAlign: 'center', padding: '40px 20px' }}>
          <div className="spinner" style={{ margin: '0 auto 12px' }} />
          <p style={{ color: 'var(--text-muted)', fontSize: 13 }}>Fetching open issues from GitHub...</p>
        </div>
      )}

      {/* Empty State - No Open Issues */}
      {!loading && issues.length === 0 && (
        <div className="card empty-state" style={{ textAlign: 'center', padding: '50px 20px' }}>
          <div style={{ fontSize: 44, marginBottom: 12 }}>✨</div>
          <h3 style={{ fontSize: 16, fontWeight: 700 }}>No open issues found</h3>
          <p style={{ color: 'var(--text-muted)', fontSize: 13, maxWidth: 420, margin: '6px auto 0' }}>
            This repository currently has no open issues to solve. You can create an issue on GitHub or select another repository.
          </p>
          <button className="btn btn-secondary btn-sm" onClick={onBackToRepos} style={{ marginTop: 16 }}>
            ← Choose Another Repository
          </button>
        </div>
      )}

      {/* Split View: Issues List (Left) + Issue Preview & Launch (Right) */}
      {!loading && issues.length > 0 && (
        <div className="issues-wizard-layout">

          {/* Left Column: Issue List */}
          <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: 10, maxHeight: 620 }}>
            <div className="card-title" style={{ fontSize: 14 }}>
              <span className="icon">🎯</span>
              <span>Open Issues ({filteredIssues.length})</span>
            </div>

            {filteredIssues.length === 0 && (
              <div style={{ textAlign: 'center', padding: '30px 10px', color: 'var(--text-muted)', fontSize: 13 }}>
                No issues match your search "{search}".
              </div>
            )}

            <div style={{ overflowY: 'auto', flex: 1, paddingRight: 4 }}>
              {filteredIssues.map(issue => {
                const isSelected = selectedIssue?.number === issue.number
                return (
                  <div
                    key={issue.number}
                    className={`issue-card-rich ${isSelected ? 'selected' : ''}`}
                    onClick={() => onSelect(issue)}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 8 }}>
                      <div style={{ fontSize: 14, fontWeight: 700, color: 'var(--text-primary)', display: 'flex', alignItems: 'center', gap: 6 }}>
                        <span style={{ color: 'var(--g-blue)' }}>#{issue.number}</span>
                        <span>{issue.title}</span>
                      </div>
                      <span className="list-item-badge badge-open">Open</span>
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 11, color: 'var(--text-muted)', flexWrap: 'wrap', marginTop: 2 }}>
                      <span>by @{issue.author}</span>
                      {issue.created_at && (
                        <span>• {new Date(issue.created_at).toLocaleDateString()}</span>
                      )}
                    </div>

                    {issue.labels?.length > 0 && (
                      <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap', marginTop: 4 }}>
                        {issue.labels.map(l => (
                          <span key={l} className="label-tag">{l}</span>
                        ))}
                      </div>
                    )}
                  </div>
                )
              })}
            </div>
          </div>

          {/* Right Column: Issue Details Preview & Action Launcher */}
          <div className="issue-preview-pane">
            {selectedIssue ? (
              <div style={{ display: 'flex', flexDirection: 'column', height: '100%', justifyContent: 'space-between', gap: 16 }}>
                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 10, marginBottom: 12 }}>
                    <div>
                      <div style={{ fontSize: 11, color: 'var(--g-blue)', textTransform: 'uppercase', fontWeight: 700, letterSpacing: '0.06em' }}>
                        Selected Issue
                      </div>
                      <h3 style={{ fontSize: 16, fontWeight: 800, marginTop: 4 }}>
                        #{selectedIssue.number}: {selectedIssue.title}
                      </h3>
                      <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 4 }}>
                        Opened by <strong>@{selectedIssue.author}</strong> on {selectedIssue.created_at ? new Date(selectedIssue.created_at).toLocaleDateString() : 'recent'}
                      </div>
                    </div>
                  </div>

                  {selectedIssue.labels?.length > 0 && (
                    <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', marginBottom: 14 }}>
                      {selectedIssue.labels.map(l => (
                        <span key={l} className="label-tag" style={{ fontSize: 11, padding: '3px 8px' }}>{l}</span>
                      ))}
                    </div>
                  )}

                  <div style={{ fontSize: 11, fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 6 }}>
                    Issue Problem Description
                  </div>
                  <div className="issue-body-rendered">
                    {selectedIssue.body || 'No detailed issue body was provided in this GitHub issue.'}
                  </div>
                </div>

                {/* Launch Button Banner */}
                <div style={{ background: 'var(--surface)', padding: 16, borderRadius: 8, border: '1px solid var(--border)', marginTop: 10 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 14, flexWrap: 'wrap' }}>
                    <div>
                      <div style={{ fontSize: 13, fontWeight: 700, color: 'var(--text-primary)' }}>
                        Ready to solve Issue #{selectedIssue.number}?
                      </div>
                      <div style={{ fontSize: 11, color: 'var(--text-muted)', marginTop: 2 }}>
                        Launches 4-stage pipeline (Planner → Coder → Tester → Reviewer).
                      </div>
                    </div>
                    <button
                      className="btn btn-primary"
                      onClick={() => onLaunch(selectedIssue)}
                      style={{ padding: '10px 22px', fontSize: 13 }}
                    >
                      🚀 Start Pipeline on #{selectedIssue.number} →
                    </button>
                  </div>
                </div>
              </div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', height: '100%', minHeight: 300, textAlign: 'center', color: 'var(--text-muted)' }}>
                <div style={{ fontSize: 40, marginBottom: 12, opacity: 0.7 }}>🎯</div>
                <h4 style={{ fontSize: 15, fontWeight: 700, color: 'var(--text-primary)', marginBottom: 6 }}>
                  Select an Issue to Preview
                </h4>
                <p style={{ fontSize: 12, maxWidth: 320 }}>
                  Click any issue on the left list to review its problem statement and launch the autonomous coding pipeline.
                </p>
              </div>
            )}
          </div>

        </div>
      )}

    </div>
  )
}
