import { useState, useEffect, useRef } from 'react'

const API_BASE = 'http://localhost:8787/api'

// Fallback sample graph demonstrating Google Quad-Color knowledge mapping
const DEMO_GRAPH = {
  nodes: [
    { id: 'Agent-Run-104', label: 'Agent Run #104: Issue #42', type: 'agent_run', color: '#4285F4', path: 'agents/run-104.md' },
    { id: 'Stage-Planner', label: 'Stage 1: Planner Context Discovery', type: 'stage', color: '#4285F4', path: 'stages/planner-104.md' },
    { id: 'File-AuthService', label: 'File: src/auth/service.py', type: 'file', color: '#4285F4', path: 'files/auth-service.md' },
    { id: 'Stage-Coder', label: 'Stage 2: OmniRoute Patch Gen', type: 'stage', color: '#FBBC04', path: 'stages/coder-104.md' },
    { id: 'Decision-TokenExpiration', label: 'Decision: Add Grace Period', type: 'decision', color: '#FBBC04', path: 'decisions/token-grace.md' },
    { id: 'Tool-ApplyPatch', label: 'Tool: apply_file_patch()', type: 'tool', color: '#FBBC04', path: 'tools/apply-patch.md' },
    { id: 'Stage-Tester', label: 'Stage 3: Pytest Suite Run', type: 'stage', color: '#EA4335', path: 'stages/tester-104.md' },
    { id: 'Error-AssertionFailed', label: 'Error: AssertionError on test_jwt()', type: 'error', color: '#EA4335', path: 'errors/jwt-test-fail.md' },
    { id: 'Repair-Attempt-1', label: 'Auto-Repair Loop Attempt #1', type: 'repair', color: '#EA4335', path: 'repairs/repair-1.md' },
    { id: 'Stage-Reviewer', label: 'Stage 4: Git Diff Audit & PR', type: 'stage', color: '#34A853', path: 'stages/reviewer-104.md' },
    { id: 'PR-43', label: 'PR #43: Fix JWT refresh race condition', type: 'pr', color: '#34A853', path: 'prs/pr-43.md' },
  ],
  edges: [
    { source: 'Agent-Run-104', target: 'Stage-Planner' },
    { source: 'Stage-Planner', target: 'File-AuthService' },
    { source: 'Stage-Planner', target: 'Stage-Coder' },
    { source: 'Stage-Coder', target: 'Decision-TokenExpiration' },
    { source: 'Stage-Coder', target: 'Tool-ApplyPatch' },
    { source: 'Stage-Coder', target: 'Stage-Tester' },
    { source: 'Stage-Tester', target: 'Error-AssertionFailed' },
    { source: 'Error-AssertionFailed', target: 'Repair-Attempt-1' },
    { source: 'Repair-Attempt-1', target: 'Stage-Coder' },
    { source: 'Stage-Tester', target: 'Stage-Reviewer' },
    { source: 'Stage-Reviewer', target: 'PR-43' },
  ],
}

export default function ObsidianGraphPanel() {
  const [vaultInfo, setVaultInfo] = useState(null)
  const [graphData, setGraphData] = useState({ nodes: [], edges: [] })
  const [selectedNode, setSelectedNode] = useState(null)
  const [filterType, setFilterType] = useState('all')
  const [loading, setLoading] = useState(true)
  const [useDemoGraph, setUseDemoGraph] = useState(false)
  const canvasRef = useRef(null)

  useEffect(() => {
    fetchData()
  }, [])

  async function fetchData() {
    setLoading(true)
    try {
      const [vRes, gRes] = await Promise.all([
        fetch(`${API_BASE}/obsidian/vault`),
        fetch(`${API_BASE}/obsidian/graph`),
      ])
      const vData = await vRes.json()
      const gData = await gRes.json()
      setVaultInfo(vData)
      if (gData.nodes && gData.nodes.length > 0) {
        setGraphData(gData)
        setUseDemoGraph(false)
      } else {
        setGraphData(DEMO_GRAPH)
        setUseDemoGraph(true)
      }
    } catch {
      setGraphData(DEMO_GRAPH)
      setUseDemoGraph(true)
    } finally {
      setLoading(false)
    }
  }

  // Draw 2D Interactive Force/Radial Canvas
  useEffect(() => {
    if (!canvasRef.current || graphData.nodes.length === 0) return

    const canvas = canvasRef.current
    const ctx = canvas.getContext('2d')
    const width = canvas.width
    const height = canvas.height

    const filteredNodes = filterType === 'all'
      ? graphData.nodes
      : graphData.nodes.filter(n => n.type === filterType)

    const nodeIds = new Set(filteredNodes.map(n => n.id))
    const filteredEdges = graphData.edges.filter(
      e => nodeIds.has(e.source) && nodeIds.has(e.target)
    )

    // Position nodes radially with center anchor
    const positions = {}
    const total = filteredNodes.length
    const radius = Math.min(width, height) * 0.38
    const centerX = width / 2
    const centerY = height / 2

    filteredNodes.forEach((node, i) => {
      const angle = (i / total) * 2 * Math.PI
      positions[node.id] = {
        x: centerX + radius * Math.cos(angle),
        y: centerY + radius * Math.sin(angle),
        ...node,
      }
    })

    // Animation / Render frame
    ctx.clearRect(0, 0, width, height)

    // Subtle background grid
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.025)'
    ctx.lineWidth = 1
    const gridSize = 30
    for (let x = 0; x < width; x += gridSize) {
      ctx.beginPath()
      ctx.moveTo(x, 0)
      ctx.lineTo(x, height)
      ctx.stroke()
    }
    for (let y = 0; y < height; y += gridSize) {
      ctx.beginPath()
      ctx.moveTo(0, y)
      ctx.lineTo(width, y)
      ctx.stroke()
    }

    // Draw Edges (WikiLinks)
    filteredEdges.forEach(edge => {
      const src = positions[edge.source]
      const tgt = positions[edge.target]
      if (src && tgt) {
        const isHighlighted = selectedNode && (selectedNode.id === src.id || selectedNode.id === tgt.id)
        ctx.strokeStyle = isHighlighted ? 'rgba(66, 133, 244, 0.8)' : 'rgba(148, 163, 184, 0.22)'
        ctx.lineWidth = isHighlighted ? 2 : 1.2
        ctx.beginPath()
        ctx.moveTo(src.x, src.y)
        ctx.lineTo(tgt.x, tgt.y)
        ctx.stroke()
      }
    })

    // Draw Nodes
    filteredNodes.forEach(node => {
      const pos = positions[node.id]
      if (!pos) return

      const isSelected = selectedNode && selectedNode.id === node.id
      const nodeColor = node.color || '#4285F4'

      // Outer Glow / Halo
      if (isSelected) {
        ctx.beginPath()
        ctx.arc(pos.x, pos.y, 16, 0, 2 * Math.PI)
        ctx.fillStyle = `${nodeColor}33`
        ctx.fill()

        ctx.beginPath()
        ctx.arc(pos.x, pos.y, 22, 0, 2 * Math.PI)
        ctx.strokeStyle = nodeColor
        ctx.lineWidth = 1.5
        ctx.setLineDash([4, 4])
        ctx.stroke()
        ctx.setLineDash([])
      }

      // Core Node Circle
      ctx.beginPath()
      ctx.arc(pos.x, pos.y, isSelected ? 9 : 7, 0, 2 * Math.PI)
      ctx.fillStyle = nodeColor
      ctx.fill()
      ctx.strokeStyle = '#0B0E14'
      ctx.lineWidth = 2
      ctx.stroke()

      // Node Label
      ctx.fillStyle = isSelected ? '#FFFFFF' : '#94A3B8'
      ctx.font = isSelected ? '600 11px Inter, sans-serif' : '500 10px Inter, sans-serif'
      ctx.textAlign = 'center'
      const labelText = node.label.length > 22 ? node.label.substring(0, 20) + '…' : node.label
      ctx.fillText(labelText, pos.x, pos.y + 20)
    })
  }, [graphData, filterType, selectedNode])

  const categories = Array.from(new Set(graphData.nodes.map(n => n.type)))

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>

      {/* Header Banner */}
      <div
        className="card"
        style={{
          background: 'linear-gradient(135deg, rgba(66, 133, 244, 0.08), rgba(52, 168, 83, 0.08))',
          borderColor: 'rgba(66, 133, 244, 0.25)',
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12 }}>
          <div>
            <h2 style={{ fontSize: 18, fontWeight: 700, margin: 0, display: 'flex', alignItems: 'center', gap: 10 }}>
              <span>🧠</span> Obsidian Second Brain Knowledge Graph
            </h2>
            <p style={{ margin: '6px 0 0', fontSize: 13, color: 'var(--text-muted)' }}>
              Connected Markdown Knowledge Graph indexing every Agent Run, Step, LLM Call, Tool Call, Decision, Error, and GitHub PR.
            </p>
          </div>
          <div style={{ display: 'flex', gap: 10 }}>
            <button className="btn btn-secondary btn-sm" onClick={fetchData}>
              🔄 Refresh Graph
            </button>
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: 12, marginTop: 18 }}>
          <div style={{ background: 'var(--surface)', padding: 12, borderRadius: 8, textAlign: 'center', border: '1px solid var(--border)' }}>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 600 }}>Vault Status</div>
            <div style={{ fontSize: 13, fontWeight: 700, color: vaultInfo?.enabled ? 'var(--g-green)' : 'var(--g-yellow)', marginTop: 4 }}>
              {vaultInfo?.enabled ? '🟢 Active & Synced' : useDemoGraph ? '🔍 Demo Preview' : '⚪ Standby'}
            </div>
          </div>

          <div style={{ background: 'var(--surface)', padding: 12, borderRadius: 8, textAlign: 'center', border: '1px solid var(--border)' }}>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 600 }}>Markdown Notes</div>
            <div style={{ fontSize: 18, fontWeight: 700, color: 'var(--g-blue)', marginTop: 4 }}>
              {graphData.nodes.length}
            </div>
          </div>

          <div style={{ background: 'var(--surface)', padding: 12, borderRadius: 8, textAlign: 'center', border: '1px solid var(--border)' }}>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 600 }}>WikiLink Edges</div>
            <div style={{ fontSize: 18, fontWeight: 700, color: 'var(--g-green)', marginTop: 4 }}>
              {graphData.edges.length}
            </div>
          </div>

          <div style={{ background: 'var(--surface)', padding: 12, borderRadius: 8, textAlign: 'center', border: '1px solid var(--border)' }}>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 600 }}>Vault Directory</div>
            <div style={{ fontSize: 11, fontWeight: 600, fontFamily: "'JetBrains Mono', monospace", color: 'var(--text-primary)', marginTop: 6, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
              {vaultInfo?.vault_path || './obsidian_vault'}
            </div>
          </div>
        </div>
      </div>

      {/* Google Quad-Color Flow Indicator */}
      <div className="card" style={{ padding: '14px 18px' }}>
        <div style={{ fontSize: 11, fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: 8 }}>
          Google Quad-Color Node Hierarchy
        </div>
        <div style={{ display: 'flex', gap: 14, flexWrap: 'wrap', fontSize: 12 }}>
          <span style={{ display: 'flex', alignItems: 'center', gap: 6, color: 'var(--g-blue)' }}>
            <span style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--g-blue)' }} />
            Stage 1 Planner & Context
          </span>
          <span style={{ display: 'flex', alignItems: 'center', gap: 6, color: 'var(--g-yellow)' }}>
            <span style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--g-yellow)' }} />
            Stage 2 Coder & Decisions
          </span>
          <span style={{ display: 'flex', alignItems: 'center', gap: 6, color: 'var(--g-red)' }}>
            <span style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--g-red)' }} />
            Stage 3 Tester, Errors & Repair
          </span>
          <span style={{ display: 'flex', alignItems: 'center', gap: 6, color: 'var(--g-green)' }}>
            <span style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--g-green)' }} />
            Stage 4 Reviewer & PRs
          </span>
        </div>
      </div>

      {/* Graph Visualizer + Node Inspector */}
      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 20 }}>

        {/* Canvas Graph View */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div className="card-title" style={{ fontSize: 14 }}>
              <span className="icon">🌐</span> Interactive Knowledge Canvas
            </div>
            <div style={{ display: 'flex', gap: 8 }}>
              <select
                style={{ padding: '4px 8px', fontSize: 12, borderRadius: 4 }}
                value={filterType}
                onChange={e => setFilterType(e.target.value)}
              >
                <option value="all">All Node Types ({graphData.nodes.length})</option>
                {categories.map(cat => (
                  <option key={cat} value={cat}>{cat} ({graphData.nodes.filter(n => n.type === cat).length})</option>
                ))}
              </select>
            </div>
          </div>

          <div style={{ position: 'relative', width: '100%', height: 420, background: '#070A0F', borderRadius: 8, overflow: 'hidden', border: '1px solid var(--border)' }}>
            {loading ? (
              <div style={{ display: 'flex', height: '100%', justifyContent: 'center', alignItems: 'center', color: 'var(--text-muted)' }}>
                Loading Knowledge Graph...
              </div>
            ) : (
              <canvas
                ref={canvasRef}
                width={650}
                height={420}
                style={{ width: '100%', height: '100%', cursor: 'pointer' }}
                onClick={(e) => {
                  const rect = e.currentTarget.getBoundingClientRect()
                  const x = (e.clientX - rect.left) * (650 / rect.width)
                  const y = (e.clientY - rect.top) * (420 / rect.height)

                  const filteredNodes = filterType === 'all'
                    ? graphData.nodes
                    : graphData.nodes.filter(n => n.type === filterType)

                  const total = filteredNodes.length
                  const radius = Math.min(650, 420) * 0.38
                  const centerX = 650 / 2
                  const centerY = 420 / 2

                  for (let i = 0; i < total; i++) {
                    const angle = (i / total) * 2 * Math.PI
                    const nx = centerX + radius * Math.cos(angle)
                    const ny = centerY + radius * Math.sin(angle)
                    const dist = Math.hypot(x - nx, y - ny)
                    if (dist <= 14) {
                      setSelectedNode(filteredNodes[i])
                      return
                    }
                  }
                  setSelectedNode(null)
                }}
              />
            )}
          </div>
        </div>

        {/* Node Inspector & Directory */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          <div className="card-title" style={{ fontSize: 14 }}>
            <span className="icon">🔍</span> Node Inspector
          </div>

          {selectedNode ? (
            <div style={{ background: 'var(--surface)', padding: 14, borderRadius: 8, borderLeft: `4px solid ${selectedNode.color || 'var(--g-blue)'}`, border: '1px solid var(--border)' }}>
              <div style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 600 }}>Active Node</div>
              <div style={{ fontSize: 14, fontWeight: 700, marginTop: 4 }}>{selectedNode.label}</div>
              <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 4 }}>
                Type: <span style={{ color: selectedNode.color, fontWeight: 600 }}>{selectedNode.type}</span>
              </div>
              <div style={{ fontSize: 11, fontFamily: "'JetBrains Mono', monospace", color: 'var(--text-muted)', marginTop: 4, wordBreak: 'break-all' }}>
                {selectedNode.path}
              </div>

              <div style={{ marginTop: 12, fontSize: 12 }}>
                <div style={{ fontWeight: 600, color: 'var(--text-muted)', marginBottom: 6 }}>Connected WikiLinks:</div>
                {graphData.edges.filter(e => e.source === selectedNode.id || e.target === selectedNode.id).map((e, idx) => (
                  <div key={idx} style={{ padding: '2px 0', color: 'var(--g-blue)', fontFamily: "'JetBrains Mono', monospace", fontSize: 11 }}>
                    {e.source === selectedNode.id ? `➡️ [[${e.target}]]` : `⬅️ [[${e.source}]]`}
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <div style={{ padding: 16, background: 'var(--surface)', borderRadius: 8, fontSize: 12, color: 'var(--text-muted)', textAlign: 'center', border: '1px solid var(--border)' }}>
              Click any node in the canvas above to inspect its metadata, Markdown file, and connected WikiLinks.
            </div>
          )}

          {/* Vault Note List */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: 6, maxHeight: 220, overflowY: 'auto' }}>
            <div style={{ fontSize: 11, fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
              Vault Note Index ({graphData.nodes.length})
            </div>
            {graphData.nodes.map(node => (
              <div
                key={node.id}
                style={{
                  padding: '6px 10px',
                  background: selectedNode?.id === node.id ? 'var(--g-blue-dim)' : 'var(--surface)',
                  borderRadius: 6,
                  fontSize: 12,
                  display: 'flex',
                  justify: 'space-between',
                  alignItems: 'center',
                  cursor: 'pointer',
                  borderLeft: `3px solid ${node.color || 'var(--g-blue)'}`,
                  border: '1px solid var(--border)',
                }}
                onClick={() => setSelectedNode(node)}
              >
                <span style={{ fontWeight: 500, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                  [[{node.label}]]
                </span>
                <span style={{ fontSize: 10, padding: '2px 6px', background: 'rgba(255,255,255,0.05)', borderRadius: 4, color: node.color, flexShrink: 0 }}>
                  {node.type}
                </span>
              </div>
            ))}
          </div>
        </div>

      </div>
    </div>
  )
}
