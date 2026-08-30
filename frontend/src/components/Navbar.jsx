export default function Navbar({ user, connected }) {
  return (
    <nav className="navbar">
      <div className="navbar-brand">
        <div className="brand-icon">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M9 19c-5 1.5-5-2.5-7-3m14 6v-3.87a3.37 3.37 0 0 0-.94-2.61c3.14-.35 6.44-1.54 6.44-7A5.44 5.44 0 0 0 20 4.77 5.07 5.07 0 0 0 19.91 1S18.73.65 16 2.48a13.38 13.38 0 0 0-7 0C6.27.65 5.09 1 5.09 1A5.07 5.07 0 0 0 5 4.77a5.44 5.44 0 0 0-1.5 3.78c0 5.42 3.3 6.61 6.44 7A3.37 3.37 0 0 0 9 18.13V22" />
          </svg>
        </div>
        <div className="brand-text">
          <h1>Side-Kick Agent</h1>
          <span>Autonomous Code Engine</span>
        </div>
      </div>

      <div className="navbar-user">
        {connected && <div className="status-dot" title="Backend connected" />}
        {!connected && <div className="status-dot" style={{ background: 'var(--danger)', boxShadow: '0 0 8px rgba(239,68,68,0.5)' }} title="Backend offline" />}
        {user?.authenticated && (
          <>
            <span className="user-name">{user.name || user.login}</span>
            {user.avatar_url && <img src={user.avatar_url} alt="avatar" className="user-avatar" />}
          </>
        )}
        {user && !user.authenticated && (
          <span className="user-name" style={{ color: 'var(--warning)' }}>GitHub not authenticated</span>
        )}
      </div>
    </nav>
  )
}
