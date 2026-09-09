import { useState, useEffect, useRef } from 'react'

const API_BASE = 'http://localhost:8787/api'

export default function ObsidianGraphPanel() {
  const [vaultInfo, setVaultInfo] = useState(null)
  const [graphData, setGraphData] = useState({ nodes: [], edges: [] })
  const [selectedNode, setSelectedNode] = useState(null)
  const [filterType, setFilterType] = useState('all')
  const [loading, setLoading] = useState(true)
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
      setVaultInfo(await vRes.json())
      setGraphData(await gRes.json())
    } catch (err) {
      console.error('Failed to fetch Obsidian graph data:', err)
    } finally {
      setLoading(false)
    }
  }

  // Draw 2D Interactive Force-like Graph on Canvas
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

    // Position nodes radially or in layered layout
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

    // Draw Edges
    ctx.lineWidth = 1.2
    filteredEdges.forEach(edge => {
      const src = positions[edge.source]
      const tgt = positions[edge.target]
      if (src && tgt) {
        ctx.strokeStyle = 'rgba(148, 163, 184, 0.25)'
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

      // Glow / Selection halo
      if (isSelected) {
        ctx.beginPath()
        ctx.arc(pos.x, pos.y, 14, 0, 2 * Math.PI)
        ctx.fillStyle = 'rgba(99, 102, 241, 0.4)'
        ctx.fill()
      }

      ctx.beginPath()
      ctx.arc(pos.x, pos.y, isSelected ? 9 : 7, 0, 2 * Math.PI)
      ctx.fillStyle = node.color || '#6366f1'
      ctx.fill()
      ctx.strokeStyle = '#0f172a'
      ctx.lineWidth = 2
      ctx.stroke()

      // Node Label
      ctx.fillStyle = isSelected ? '#f8fafc' : '#94a3b8'
      ctx.font = isSelected ? '600 11px Inter, sans-serif' : '10px Inter, sans-serif'
      ctx.textAlign = 'center'
      ctx.fillText(
        node.label.length > 20 ? node.label.substring(0, 18) + '…' : node.label,
        pos.x,
        pos.y + 20
      )
    })
  }, [graphData, filterType, selectedNode])

  const categories = Array.from(new Set(graphData.nodes.map(n => n.type)))

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>

      {/* Header Banner */}
      <div className="card" style={{ background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(168, 85, 247, 0.1) 100%)', borderColor: 'rgba(99, 102, 241, 0.2)' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <h2 style={{ fontSize: 20, fontWeight: 700, margin: 0, display: 'flex', alignItems: 'center', gap: 10 }}>
              <span>🧠</span> Obsidian Second Brain Graph
            </h2>
            <p style={{ margin: '6px 0 0', fontSize: 13, color: 'var(--text-muted)' }}>
              Connected Markdown Knowledge Graph indexing every Agent Run, Step, LLM Call, Tool Call, Decision, Error, and GitHub Action.
            </p>
          </div>
          <button className="btn btn-secondary btn-sm" onClick={fetchData}>
            🔄 Refresh Graph
          </button>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 16, marginTop: 20 }}>
          <div style={{ background: 'var(--surface)', padding: 12, borderRadius: 8, textAlign: 'center' }}>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Vault Status</div>
            <div style={{ fontSize: 14, fontWeight: 700, color: vaultInfo?.enabled ? 'var(--success)' : 'var(--warning)', marginTop: 4 }}>
              {vaultInfo?.enabled ? '🟢 Active' : '⚪ Disabled'}
            </div>
          </div>

          <div style={{ background: 'var(--surface)', padding: 12, borderRadius: 8, textAlign: 'center' }}>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Total Markdown Notes</div>
            <div style={{ fontSize: 18, fontWeight: 700, color: 'var(--accent)', marginTop: 4 }}>
              {vaultInfo?.total_notes ?? 0}
            </div>
          </div>

          <div style={{ background: 'var(--surface)', padding: 12, borderRadius: 8, textAlign: 'center' }}>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'uppercase' }}>WikiLink Edges</div>
            <div style={{ fontSize: 18, fontWeight: 700, color: 'var(--accent-2)', marginTop: 4 }}>
              {vaultInfo?.total_edges ?? 0}
            </div>
          </div>

          <div style={{ background: 'var(--surface)', padding: 12, borderRadius: 8, textAlign: 'center' }}>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Vault Path</div>
            <div style={{ fontSize: 11, fontWeight: 600, fontFamily: 'monospace', color: 'var(--text)', marginTop: 6, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }} title={vaultInfo?.vault_path}>
              {vaultInfo?.vault_path || 'obsidian_vault'}
            </div>
          </div>
        </div>
      </div>

      {/* Architecture Flow Banner matching user prompt diagram */}
      <div className="card">
        <div style={{ fontSize: 12, fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 12 }}>
          Obsidian Graph Architecture Flow
        </div>
        <div style={{ background: '#090d16', padding: 16, borderRadius: 8, fontFamily: "'JetBrains Mono', monospace", fontSize: 12, color: '#94a3b8', lineHeight: 1.5, overflowX: 'auto' }}>
          <span style={{ color: '#6366f1' }}>GitHub Coding Agent (server.py)</span> → <span style={{ color: '#3b82f6' }}>Agent Orchestrator</span> → [<span style={{ color: '#10b981' }}>Planner</span> → <span style={{ color: '#10b981' }}>Coder</span> → <span style={{ color: '#10b981' }}>Tester</span> → <span style={{ color: '#10b981' }}>Reviewer</span>]<br/>
          &nbsp;&nbsp;&nbsp;&nbsp;↓<br/>
          [<span style={{ color: '#ec4899' }}>LLM Call</span> | <span style={{ color: '#f59e0b' }}>Tool Call</span> | <span style={{ color: '#64748b' }}>GitHub PR</span>] → <span style={{ color: '#a855f7' }}>Obsidian Markdown Layer</span> → <span style={{ color: '#8b5cf6' }}>Graph View (Agent → Step → Tool → Model → Decision → Result/Error)</span>
        </div>
      </div>

      {/* Graph Visualizer + Node Inspector */}
      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 20 }}>

        {/* Canvas Graph View */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div style={{ fontSize: 14, fontWeight: 600 }}>Graph View Visualization</div>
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

          <div style={{ position: 'relative', width: '100%', height: 420, background: '#060a12', borderRadius: 8, overflow: 'hidden', border: '1px solid var(--border)' }}>
            {loading ? (
              <div style={{ display: 'flex', height: '100%', justifyContent: 'center', alignItems: 'center', color: 'var(--text-muted)' }}>
                Loading Obsidian Graph...
              </div>
            ) : graphData.nodes.length === 0 ? (
              <div style={{ display: 'flex', height: '100%', justifyContent: 'center', alignItems: 'center', color: 'var(--text-muted)', flexDirection: 'column', gap: 8 }}>
                <span>📭 No notes in Obsidian vault yet.</span>
                <span style={{ fontSize: 12 }}>Run a GitHub Coding Agent job to auto-generate graph nodes!</span>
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

                  // Find clicked node
                  const total = graphData.nodes.length
                  const radius = Math.min(650, 420) * 0.38
                  const centerX = 650 / 2
                  const centerY = 420 / 2

                  for (let i = 0; i < total; i++) {
                    const angle = (i / total) * 2 * Math.PI
                    const nx = centerX + radius * Math.cos(angle)
                    const ny = centerY + radius * Math.sin(angle)
                    const dist = Math.hypot(x - nx, y - ny)
                    if (dist <= 12) {
                      setSelectedNode(graphData.nodes[i])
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
          <div style={{ fontSize: 14, fontWeight: 600 }}>Node Inspector & Vault Notes</div>

          {selectedNode ? (
            <div style={{ background: 'var(--surface)', padding: 16, borderRadius: 8, borderLeft: `4px solid ${selectedNode.color}` }}>
              <div style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Selected Node</div>
              <div style={{ fontSize: 15, fontWeight: 700, marginTop: 4 }}>{selectedNode.label}</div>
              <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 4 }}>Type: <span style={{ color: selectedNode.color, fontWeight: 600 }}>{selectedNode.type}</span></div>
              <div style={{ fontSize: 11, fontFamily: 'monospace', color: 'var(--text-muted)', marginTop: 4 }}>{selectedNode.path}</div>

              <div style={{ marginTop: 12, fontSize: 12 }}>
                <div style={{ fontWeight: 600, color: 'var(--text-muted)', marginBottom: 4 }}>Connected WikiLinks:</div>
                {graphData.edges.filter(e => e.source === selectedNode.id || e.target === selectedNode.id).map((e, idx) => (
                  <div key={idx} style={{ padding: '2px 0', color: 'var(--accent)' }}>
                    {e.source === selectedNode.id ? `➡️ [[${e.target}]]` : `⬅️ [[${e.source}]]`}
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <div style={{ padding: 16, background: 'var(--surface)', borderRadius: 8, fontSize: 12, color: 'var(--text-muted)' }}>
              Click any node in the graph preview to inspect its type, Markdown path, and WikiLinks!
            </div>
          )}

          {/* Vault Note List */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8, maxHeight: 220, overflowY: 'auto' }}>
            <div style={{ fontSize: 12, fontWeight: 600, color: 'var(--text-muted)' }}>Vault Notes Index ({graphData.nodes.length})</div>
            {graphData.nodes.map(node => (
              <div
                key={node.id}
                style={{
                  padding: '6px 10px',
                  background: selectedNode?.id === node.id ? 'rgba(99, 102, 241, 0.15)' : 'var(--surface)',
                  borderRadius: 6,
                  fontSize: 12,
                  display: 'flex',
                  justify: 'space-between',
                  alignItems: 'center',
                  cursor: 'pointer',
                  borderLeft: `3px solid ${node.color}`,
                }}
                onClick={() => setSelectedNode(node)}
              >
                <span style={{ fontWeight: 500 }}>[[{node.label}]]</span>
                <span style={{ fontSize: 10, padding: '2px 6px', background: 'rgba(255,255,255,0.05)', borderRadius: 4, color: node.color }}>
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