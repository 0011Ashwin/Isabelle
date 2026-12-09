export default function Navbar({ user, connected }) {
  return (
    <>
      <div className="google-gradient-bar" />
      <nav className="navbar">
        <div className="navbar-brand">
          <div className="google-logo-cluster">
            {/* Google Quad-Color Quad-Dot SVG */}
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
              <circle cx="7" cy="7" r="4" fill="var(--g-blue)" />
              <circle cx="17" cy="7" r="4" fill="var(--g-red)" />
              <circle cx="7" cy="17" r="4" fill="var(--g-yellow)" />
              <circle cx="17" cy="17" r="4" fill="var(--g-green)" />
            </svg>
          </div>
          <div className="brand-text">
            <h1>
              Isabelle
              <span className="brand-badge">Agent v2.4</span>
            </h1>
            <span>Autonomous GitHub Coding Engine • Second Brain</span>
          </div>
        </div>

        <div className="navbar-actions">
          <div className={`connection-pill ${connected ? 'online' : 'offline'}`}>
            <span
              style={{
                width: 8,
                height: 8,
                borderRadius: '50%',
                background: connected ? 'var(--g-green)' : 'var(--g-red)',
                boxShadow: connected ? '0 0 8px var(--g-green)' : '0 0 8px var(--g-red)',
              }}
            />
            {connected ? 'FastAPI Connected' : 'Server Offline'}
          </div>

          {user?.authenticated && (
            <div className="user-profile-badge">
              {user.avatar_url && (
                <img src={user.avatar_url} alt={user.login} className="user-avatar" />
              )}
              <span className="user-name">{user.name || user.login}</span>
            </div>
          )}

          {user && !user.authenticated && (
            <div className="user-profile-badge" style={{ borderColor: 'var(--g-yellow)' }}>
              <span style={{ fontSize: 12, color: 'var(--g-yellow)', fontWeight: 600 }}>
                GitHub CLI: Not Logged In
              </span>
            </div>
          )}
        </div>
      </nav>
    </>
  )
}
