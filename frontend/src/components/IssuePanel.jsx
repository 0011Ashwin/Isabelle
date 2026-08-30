export default function IssuePanel({ issues, selectedIssue, onSelect, loading, selectedRepo }) {
  if (!selectedRepo) {
    return (
      <div className="card">
        <div className="card-header">
          <div className="card-title">
            <span className="icon">🎯</span> Issues
          </div>
        </div>
        <div className="empty-state">
          <div className="icon">👈</div>
          <h3>Select a repository</h3>
          <p>Choose a repo from the list above to view its open issues</p>
        </div>
      </div>
    )
  }

  return (
    <div className="card">
      <div className="card-header">
        <div className="card-title">
          <span className="icon">🎯</span>
          Issues
          <span style={{ fontSize: 12, color: 'var(--text-muted)', fontWeight: 400 }}>
            ({issues.length})
          </span>
        </div>
        {loading && <div className="spinner" />}
      </div>

      {issues.length === 0 && !loading && (
        <div className="empty-state">
          <div className="icon">✨</div>
          <h3>No open issues</h3>
          <p>This repository has no open issues to solve</p>
        </div>
      )}

      <div style={{ maxHeight: 300, overflowY: 'auto' }}>
        {issues.map((issue) => (
          <div
            key={issue.number}
            className={`list-item ${selectedIssue?.number === issue.number ? 'selected' : ''}`}
            onClick={() => onSelect(issue)}
          >
            <div className="list-item-info">
              <div className="list-item-title">
                <span style={{ color: 'var(--accent)', marginRight: 8, fontWeight: 700, fontSize: 13 }}>
                  #{issue.number}
                </span>
                {issue.title}
              </div>
              <div className="list-item-subtitle">
                by {issue.author} • {issue.created_at ? new Date(issue.created_at).toLocaleDateString() : ''}
                {issue.labels?.length > 0 && (
                  <span style={{ marginLeft: 8 }}>
                    {issue.labels.map(l => (
                      <span key={l} className="label-tag">{l}</span>
                    ))}
                  </span>
                )}
              </div>
            </div>
            <span className="list-item-badge badge-open">Open</span>
          </div>
        ))}
      </div>
    </div>
  )
}
