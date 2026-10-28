import { useState, useMemo } from 'react'

export default function RepoPanel({ repos, selectedRepo, onSelect, loading, onRefresh }) {
  const [search, setSearch] = useState('')
  const [filterType, setFilterType] = useState('all') // 'all' | 'public' | 'private'

  const filteredRepos = useMemo(() => {
    return repos.filter(r => {
      const matchesSearch =
        !search.trim() ||
        r.nameWithOwner.toLowerCase().includes(search.toLowerCase()) ||
        (r.description && r.description.toLowerCase().includes(search.toLowerCase()))

      const matchesType =
        filterType === 'all' ||
        (filterType === 'private' && r.isPrivate) ||
        (filterType === 'public' && !r.isPrivate)

      return matchesSearch && matchesType
    })
  }, [repos, search, filterType])

  const stats = useMemo(() => {
    const total = repos.length
    const priv = repos.filter(r => r.isPrivate).length
    const pub = total - priv
    return { total, priv, pub }
  }, [repos])

  return (
    <div className="fade-in" style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>

      {/* Header & Stats Banner */}
      <div className="card" style={{ background: 'linear-gradient(135deg, rgba(66, 133, 244, 0.07), rgba(52, 168, 83, 0.05))' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 14 }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <span style={{ fontSize: 24 }}>📂</span>
              <h2 style={{ fontSize: 18, fontWeight: 800, margin: 0 }}>Select a GitHub Repository</h2>
            </div>
            <p style={{ margin: '6px 0 0', fontSize: 13, color: 'var(--text-muted)' }}>
              Choose a repository to discover issues and launch the autonomous multi-stage coding agent.
            </p>
          </div>
          {onRefresh && (
            <button className="btn btn-secondary btn-sm" onClick={onRefresh} disabled={loading}>
              {loading ? 'Refreshing...' : '🔄 Refresh Repositories'}
            </button>
          )}
        </div>

        {/* Repository Statistics Row */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))', gap: 12, marginTop: 18 }}>
          <div style={{ background: 'var(--surface)', padding: 12, borderRadius: 8, textAlign: 'center', border: '1px solid var(--border)' }}>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 600 }}>Total Repos</div>
            <div style={{ fontSize: 20, fontWeight: 800, color: 'var(--g-blue)', marginTop: 2 }}>{stats.total}</div>
          </div>
          <div style={{ background: 'var(--surface)', padding: 12, borderRadius: 8, textAlign: 'center', border: '1px solid var(--border)' }}>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 600 }}>Public</div>
            <div style={{ fontSize: 20, fontWeight: 800, color: 'var(--g-green)', marginTop: 2 }}>{stats.pub}</div>
          </div>
          <div style={{ background: 'var(--surface)', padding: 12, borderRadius: 8, textAlign: 'center', border: '1px solid var(--border)' }}>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 600 }}>Private</div>
            <div style={{ fontSize: 20, fontWeight: 800, color: 'var(--g-yellow)', marginTop: 2 }}>{stats.priv}</div>
          </div>
          <div style={{ background: 'var(--surface)', padding: 12, borderRadius: 8, textAlign: 'center', border: '1px solid var(--border)' }}>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 600 }}>Filtered View</div>
            <div style={{ fontSize: 20, fontWeight: 800, color: 'var(--text-primary)', marginTop: 2 }}>{filteredRepos.length}</div>
          </div>
        </div>
      </div>

      {/* Filter & Search Bar */}
      <div className="card" style={{ padding: '14px 18px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 14, flexWrap: 'wrap' }}>
          <div style={{ display: 'flex', flex: 1, minWidth: 260, gap: 10, alignItems: 'center' }}>
            <span style={{ color: 'var(--text-muted)', fontSize: 14 }}>🔍</span>
            <input
              className="input input-sm"
              type="text"
              placeholder="Search repositories by name or description..."
              value={search}
              onChange={e => setSearch(e.target.value)}
              style={{ fontSize: 13, flex: 1 }}
            />
          </div>

          <div style={{ display: 'flex', gap: 6 }}>
            <button
              className={`btn btn-sm ${filterType === 'all' ? 'btn-primary' : 'btn-ghost'}`}
              onClick={() => setFilterType('all')}
            >
              All ({repos.length})
            </button>
            <button
              className={`btn btn-sm ${filterType === 'public' ? 'btn-primary' : 'btn-ghost'}`}
              onClick={() => setFilterType('public')}
            >
              🌐 Public ({stats.pub})
            </button>
            <button
              className={`btn btn-sm ${filterType === 'private' ? 'btn-primary' : 'btn-ghost'}`}
              onClick={() => setFilterType('private')}
            >
              🔒 Private ({stats.priv})
            </button>
          </div>
        </div>
      </div>

      {/* Loading state */}
      {loading && (
        <div className="card" style={{ textAlign: 'center', padding: '40px 20px' }}>
          <div className="spinner" style={{ margin: '0 auto 12px' }} />
          <p style={{ color: 'var(--text-muted)', fontSize: 13 }}>Fetching your GitHub repositories...</p>
        </div>
      )}

      {/* Empty State */}
      {!loading && repos.length === 0 && (
        <div className="card empty-state" style={{ textAlign: 'center', padding: '50px 20px' }}>
          <div style={{ fontSize: 40, marginBottom: 12 }}>🔍</div>
          <h3>No repositories found</h3>
          <p style={{ color: 'var(--text-muted)', fontSize: 13, maxWidth: 400, margin: '6px auto 0' }}>
            Make sure you are authenticated with the GitHub CLI (`gh auth login`).
          </p>
        </div>
      )}

      {/* No Search Matches */}
      {!loading && repos.length > 0 && filteredRepos.length === 0 && (
        <div className="card empty-state" style={{ textAlign: 'center', padding: '40px 20px' }}>
          <div style={{ fontSize: 32, marginBottom: 10 }}>🔍</div>
          <h3>No matching repositories</h3>
          <p style={{ color: 'var(--text-muted)', fontSize: 13 }}>
            No repositories match "{search}".
          </p>
          <button className="btn btn-ghost btn-sm" onClick={() => { setSearch(''); setFilterType('all'); }} style={{ marginTop: 12 }}>
            Clear Search Filter
          </button>
        </div>
      )}

      {/* Repository Cards Grid */}
      {!loading && filteredRepos.length > 0 && (
        <div className="repo-grid">
          {filteredRepos.map((repo) => {
            const isSelected = selectedRepo?.nameWithOwner === repo.nameWithOwner
            return (
              <div
                key={repo.nameWithOwner}
                className="repo-card"
                style={{
                  borderColor: isSelected ? 'var(--g-blue)' : undefined,
                  boxShadow: isSelected ? '0 0 20px rgba(66, 133, 244, 0.25)' : undefined,
                }}
                onClick={() => onSelect(repo)}
              >
                <div>
                  <div className="repo-card-header">
                    <div className="repo-card-title">
                      <span style={{ color: 'var(--g-blue)' }}>📁</span>
                      <span>{repo.nameWithOwner}</span>
                    </div>
                    <span className={`list-item-badge ${repo.isPrivate ? 'badge-private' : 'badge-public'}`}>
                      {repo.isPrivate ? '🔒 Private' : '🌐 Public'}
                    </span>
                  </div>

                  <p className="repo-card-desc">
                    {repo.description || 'No description provided for this repository.'}
                  </p>
                </div>

                <div className="repo-card-footer">
                  <span style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                    <span style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--g-green)' }} />
                    Default Branch
                  </span>
                  <div className="repo-card-action">
                    <span>View Issues</span>
                    <span>→</span>
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      )}

    </div>
  )
}
