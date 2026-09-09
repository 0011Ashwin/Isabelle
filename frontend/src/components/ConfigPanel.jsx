import { useState, useEffect } from 'react'

export default function ConfigPanel({ config, onUpdate }) {
  const [form, setForm] = useState({
    base_url: '',
    api_key: '',
    model: '',
    auto_pr: true,
    max_repair_attempts: 3,
    obsidian_vault_path: '',
    obsidian_enabled: true,
  })
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    if (config) {
      setForm(f => ({
        ...f,
        base_url: config.base_url || '',
        model: config.model || '',
        auto_pr: config.auto_pr ?? true,
        max_repair_attempts: config.max_repair_attempts ?? 3,
        obsidian_vault_path: config.obsidian_vault_path || '',
        obsidian_enabled: config.obsidian_enabled ?? true,
      }))
    }
  }, [config])

  function handleSave() {
    const payload = {}
    if (form.base_url) payload.base_url = form.base_url
    if (form.api_key) payload.api_key = form.api_key
    if (form.model) payload.model = form.model
    payload.auto_pr = form.auto_pr
    payload.max_repair_attempts = form.max_repair_attempts
    if (form.obsidian_vault_path) payload.obsidian_vault_path = form.obsidian_vault_path
    payload.obsidian_enabled = form.obsidian_enabled
    onUpdate(payload)
    setSaved(true)
    setTimeout(() => setSaved(false), 2000)
  }

  return (
    <div className="card">
      <div className="card-header">
        <div className="card-title"><span className="icon">⚙️</span> Agent Configuration</div>
        <button className="btn btn-primary btn-sm" onClick={handleSave}>
          {saved ? '✓ Saved' : '💾 Save'}
        </button>
      </div>

      <div className="config-grid">
        <div className="input-group full">
          <label>OmniRoute Base URL</label>
          <input
            className="input input-mono"
            value={form.base_url}
            onChange={e => setForm(f => ({ ...f, base_url: e.target.value }))}
            placeholder="http://localhost:20128"
          />
        </div>

        <div className="input-group">
          <label>API Key</label>
          <input
            className="input input-mono"
            type="password"
            value={form.api_key}
            onChange={e => setForm(f => ({ ...f, api_key: e.target.value }))}
            placeholder="Leave blank to keep current"
          />
        </div>

        <div className="input-group">
          <label>Model</label>
          <input
            className="input input-mono"
            value={form.model}
            onChange={e => setForm(f => ({ ...f, model: e.target.value }))}
            placeholder="auto/best-free"
          />
        </div>

        <div className="input-group">
          <label>Auto PR</label>
          <select
            value={form.auto_pr ? 'true' : 'false'}
            onChange={e => setForm(f => ({ ...f, auto_pr: e.target.value === 'true' }))}
          >
            <option value="true">Enabled</option>
            <option value="false">Disabled (Dry Run)</option>
          </select>
        </div>

        <div className="input-group">
          <label>Max Repair Attempts</label>
          <input
            className="input"
            type="number"
            min="0"
            max="10"
            value={form.max_repair_attempts}
            onChange={e => setForm(f => ({ ...f, max_repair_attempts: parseInt(e.target.value) || 0 }))}
          />
        </div>

        <div className="input-group full">
          <label>Obsidian Vault Path (Second Brain)</label>
          <input
            className="input input-mono"
            value={form.obsidian_vault_path}
            onChange={e => setForm(f => ({ ...f, obsidian_vault_path: e.target.value }))}
            placeholder="Relative or absolute path to Obsidian Vault"
          />
        </div>

        <div className="input-group">
          <label>Obsidian Knowledge Graph</label>
          <select
            value={form.obsidian_enabled ? 'true' : 'false'}
            onChange={e => setForm(f => ({ ...f, obsidian_enabled: e.target.value === 'true' }))}
          >
            <option value="true">Enabled (Auto-Sync Notes)</option>
            <option value="false">Disabled</option>
          </select>
        </div>
      </div>

      <div style={{ marginTop: 24, padding: 16, background: 'var(--surface)', borderRadius: 'var(--radius-sm)' }}>
        <div style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 8, fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.08em' }}>
          Current Runtime
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12, fontSize: 13 }}>
          <div><span style={{ color: 'var(--text-muted)' }}>Endpoint:</span> <span style={{ color: 'var(--accent)', fontFamily: "'JetBrains Mono', monospace", fontSize: 12 }}>{config?.base_url || '—'}</span></div>
          <div><span style={{ color: 'var(--text-muted)' }}>Model:</span> <span style={{ color: 'var(--accent-2)', fontFamily: "'JetBrains Mono', monospace", fontSize: 12 }}>{config?.model || '—'}</span></div>
          <div><span style={{ color: 'var(--text-muted)' }}>Auto PR:</span> <span style={{ color: config?.auto_pr ? 'var(--success)' : 'var(--warning)' }}>{config?.auto_pr ? 'Enabled' : 'Disabled'}</span></div>
          <div><span style={{ color: 'var(--text-muted)' }}>Repairs:</span> <span>{config?.max_repair_attempts ?? '—'}</span></div>
          <div style={{ gridColumn: '1 / -1' }}><span style={{ color: 'var(--text-muted)' }}>Obsidian Vault:</span> <span style={{ color: 'var(--accent)', fontFamily: "'JetBrains Mono', monospace", fontSize: 12 }}>{config?.obsidian_vault_path || '—'}</span></div>
        </div>
      </div>
    </div>
  )
}
