export default function RepoPanel({ repos, selectedRepo, onSelect, loading }) {
  return (
    <div className="card">
      <div className="card-header">
        <div className="card-title">
          <span className="icon">📂</span>
          Repositories
          <span style={{ fontSize: 12, color: 'var(--text-muted)', fontWeight: 400 }}>
            ({repos.length})
          </span>
        </div>
        {loading && <div className="spinner" />}
      </div>

      {repos.length === 0 && !loading && (
        <div className="empty-state">
          <div className="icon">🔍</div>
          <h3>No repositories found</h3>
          <p>Make sure you're authenticated with GitHub CLI</p>
        </div>
      )}

      <div style={{ maxHeight: 280, overflowY: 'auto' }}>
        {repos.map((repo) => (
          <div
            key={repo.nameWithOwner}
            className={`list-item ${selectedRepo?.nameWithOwner === repo.nameWithOwner ? 'selected' : ''}`}
            onClick={() => onSelect(repo)}
          >
            <div className="list-item-info">
              <div className="list-item-title">{repo.nameWithOwner}</div>
              {repo.description && (
                <div className="list-item-subtitle">{repo.description}</div>
              )}
            </div>
            <span className={`list-item-badge ${repo.isPrivate ? 'badge-private' : 'badge-public'}`}>
              {repo.isPrivate ? '🔒 Private' : '🌐 Public'}
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}
