export default function VectorBackground() {
  return (
    <div className="vector-bg">
      <div className="vector-grid" />
      <div className="vector-dots" />
      <div className="float-shape" />
      <div className="float-shape" />
      <div className="float-shape" />
      <svg style={{ position: 'absolute', width: '100%', height: '100%', opacity: 0.04 }} viewBox="0 0 1440 900" preserveAspectRatio="none">
        <path d="M0 600 Q 360 500, 720 620 T 1440 580" stroke="url(#g1)" strokeWidth="1.5" fill="none" />
        <path d="M0 300 Q 400 200, 800 350 T 1440 280" stroke="url(#g2)" strokeWidth="1" fill="none" />
        <path d="M0 750 Q 300 680, 700 770 T 1440 720" stroke="url(#g3)" strokeWidth="1" fill="none" />
        {/* Geometric shapes */}
        <polygon points="200,100 240,160 160,160" stroke="rgba(99,179,237,0.3)" strokeWidth="0.5" fill="none" />
        <polygon points="1200,200 1240,260 1160,260" stroke="rgba(124,58,237,0.3)" strokeWidth="0.5" fill="none" />
        <circle cx="900" cy="150" r="30" stroke="rgba(16,185,129,0.2)" strokeWidth="0.5" fill="none" />
        <rect x="100" y="400" width="40" height="40" rx="4" stroke="rgba(99,179,237,0.2)" strokeWidth="0.5" fill="none" transform="rotate(45 120 420)" />
        <circle cx="1300" cy="600" r="20" stroke="rgba(245,158,11,0.2)" strokeWidth="0.5" fill="none" />
        <polygon points="700,50 720,80 680,80" stroke="rgba(99,179,237,0.15)" strokeWidth="0.5" fill="none" />
        {/* Connecting lines */}
        <line x1="200" y1="130" x2="900" y2="150" stroke="rgba(99,179,237,0.06)" strokeWidth="0.5" />
        <line x1="900" y1="150" x2="1200" y2="230" stroke="rgba(124,58,237,0.06)" strokeWidth="0.5" />
        <defs>
          <linearGradient id="g1"><stop offset="0%" stopColor="transparent" /><stop offset="50%" stopColor="#63b3ed" /><stop offset="100%" stopColor="transparent" /></linearGradient>
          <linearGradient id="g2"><stop offset="0%" stopColor="transparent" /><stop offset="50%" stopColor="#7c3aed" /><stop offset="100%" stopColor="transparent" /></linearGradient>
          <linearGradient id="g3"><stop offset="0%" stopColor="transparent" /><stop offset="50%" stopColor="#10b981" /><stop offset="100%" stopColor="transparent" /></linearGradient>
        </defs>
      </svg>
    </div>
  )
}
