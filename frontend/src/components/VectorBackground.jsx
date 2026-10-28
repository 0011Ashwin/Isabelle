export default function VectorBackground() {
  return (
    <div className="vector-bg">
      <div className="vector-grid" />
      <div className="vector-dots" />
      <div className="float-shape" />
      <div className="float-shape" />
      <div className="float-shape" />
      <div className="float-shape" />
      <svg
        style={{ position: 'absolute', width: '100%', height: '100%', opacity: 0.05 }}
        viewBox="0 0 1440 900"
        preserveAspectRatio="none"
      >
        <path d="M0 600 Q 360 500, 720 620 T 1440 580" stroke="url(#g-blue-grad)" strokeWidth="1.5" fill="none" />
        <path d="M0 300 Q 400 200, 800 350 T 1440 280" stroke="url(#g-red-grad)" strokeWidth="1.2" fill="none" />
        <path d="M0 750 Q 300 680, 700 770 T 1440 720" stroke="url(#g-green-grad)" strokeWidth="1.5" fill="none" />
        <path d="M0 450 Q 500 400, 900 480 T 1440 420" stroke="url(#g-yellow-grad)" strokeWidth="1" fill="none" />

        {/* Geometric Google Nodes */}
        <circle cx="220" cy="140" r="16" stroke="rgba(66,133,244,0.4)" strokeWidth="1" fill="rgba(66,133,244,0.06)" />
        <circle cx="1220" cy="220" r="22" stroke="rgba(234,67,53,0.4)" strokeWidth="1" fill="rgba(234,67,53,0.06)" />
        <circle cx="950" cy="180" r="18" stroke="rgba(52,168,83,0.4)" strokeWidth="1" fill="rgba(52,168,83,0.06)" />
        <circle cx="110" cy="420" r="14" stroke="rgba(251,188,4,0.4)" strokeWidth="1" fill="rgba(251,188,4,0.06)" />

        {/* Constellation Link Lines */}
        <line x1="220" y1="140" x2="950" y2="180" stroke="rgba(66,133,244,0.12)" strokeWidth="0.8" strokeDasharray="4 4" />
        <line x1="950" y1="180" x2="1220" y2="220" stroke="rgba(52,168,83,0.12)" strokeWidth="0.8" strokeDasharray="4 4" />
        <line x1="110" y1="420" x2="220" y2="140" stroke="rgba(251,188,4,0.12)" strokeWidth="0.8" strokeDasharray="4 4" />

        <defs>
          <linearGradient id="g-blue-grad">
            <stop offset="0%" stopColor="transparent" />
            <stop offset="50%" stopColor="#4285f4" />
            <stop offset="100%" stopColor="transparent" />
          </linearGradient>
          <linearGradient id="g-red-grad">
            <stop offset="0%" stopColor="transparent" />
            <stop offset="50%" stopColor="#ea4335" />
            <stop offset="100%" stopColor="transparent" />
          </linearGradient>
          <linearGradient id="g-green-grad">
            <stop offset="0%" stopColor="transparent" />
            <stop offset="50%" stopColor="#34a853" />
            <stop offset="100%" stopColor="transparent" />
          </linearGradient>
          <linearGradient id="g-yellow-grad">
            <stop offset="0%" stopColor="transparent" />
            <stop offset="50%" stopColor="#fbbc04" />
            <stop offset="100%" stopColor="transparent" />
          </linearGradient>
        </defs>
      </svg>
    </div>
  )
}
