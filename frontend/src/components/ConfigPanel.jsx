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
        <div className="card-title">
          <span className="icon">⚙️</span> Runtime & Agent Configuration
        </div>
        <button className="btn btn-primary btn-sm" onClick={handleSave}>
          {saved ? '✓ Config Saved' : '💾 Save Settings'}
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
          <label>API Key / Bearer Token</label>
          <input
            className="input input-mono"
            type="password"
            value={form.api_key}
            onChange={e => setForm(f => ({ ...f, api_key: e.target.value }))}
            placeholder="Leave blank to preserve current"
          />
        </div>

        <div className="input-group">
          <label>OmniRoute Model</label>
          <input
            className="input input-mono"
            value={form.model}
            onChange={e => setForm(f => ({ ...f, model: e.target.value }))}
            placeholder="auto/best-free"
          />
        </div>

        <div className="input-group">
          <label>Autonomous Pull Request (Stage 4)</label>
          <select
            value={form.auto_pr ? 'true' : 'false'}
            onChange={e => setForm(f => ({ ...f, auto_pr: e.target.value === 'true' }))}
          >
            <option value="true">✅ Enabled (Create GitHub PR)</option>
            <option value="false">⏸️ Disabled (Dry Run / Local Only)</option>
          </select>
        </div>

        <div className="input-group">
          <label>Max Self-Healing Repair Attempts (Stage 3)</label>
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
          <label>Obsidian Vault Directory (Second Brain Graph)</label>
          <input
            className="input input-mono"
            value={form.obsidian_vault_path}
            onChange={e => setForm(f => ({ ...f, obsidian_vault_path: e.target.value }))}
            placeholder="Relative or absolute path (e.g. ./obsidian_vault)"
          />
        </div>

        <div className="input-group">
          <label>Obsidian Auto-Sync Engine</label>
          <select
            value={form.obsidian_enabled ? 'true' : 'false'}
            onChange={e => setForm(f => ({ ...f, obsidian_enabled: e.target.value === 'true' }))}
          >
            <option value="true">🟢 Enabled (Generate Markdown & WikiLinks)</option>
            <option value="false">⚪ Disabled</option>
          </select>
        </div>
      </div>

      <div style={{ marginTop: 24, padding: 16, background: 'var(--surface)', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border)' }}>
        <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 10, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.08em' }}>
          Active Environment Diagnostics
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 12, fontSize: 13 }}>
          <div>
            <span style={{ color: 'var(--text-muted)' }}>OmniRoute LLM:</span>{' '}
            <span style={{ color: 'var(--g-blue)', fontFamily: "'JetBrains Mono', monospace", fontSize: 12 }}>
              {config?.base_url || 'http://localhost:20128'}
            </span>
          </div>
          <div>
            <span style={{ color: 'var(--text-muted)' }}>Model ID:</span>{' '}
            <span style={{ color: 'var(--g-yellow)', fontFamily: "'JetBrains Mono', monospace", fontSize: 12 }}>
              {config?.model || 'auto/best-free'}
            </span>
          </div>
          <div>
            <span style={{ color: 'var(--text-muted)' }}>Auto PR:</span>{' '}
            <span style={{ color: config?.auto_pr ? 'var(--g-green)' : 'var(--g-red)', fontWeight: 600 }}>
              {config?.auto_pr ? 'Enabled' : 'Disabled'}
            </span>
          </div>
          <div>
            <span style={{ color: 'var(--text-muted)' }}>Repair Retries:</span>{' '}
            <span style={{ color: 'var(--g-red)', fontWeight: 600 }}>{config?.max_repair_attempts ?? 3} cycles</span>
          </div>
          <div style={{ gridColumn: '1 / -1' }}>
            <span style={{ color: 'var(--text-muted)' }}>Vault Storage:</span>{' '}
            <span style={{ color: 'var(--text-primary)', fontFamily: "'JetBrains Mono', monospace", fontSize: 12 }}>
              {config?.obsidian_vault_path || './obsidian_vault'}
            </span>
          </div>
        </div>
      </div>
    </div>
  )
}
