# Autonomous GitHub Coding Agent with Obsidian Second Brain

An autonomous AI coding agent system powered by **OmniRoute** and integrated with **Obsidian Knowledge Graph** as a Second Brain.

---

## 🧠 Architecture & Second Brain Layer

```
                    ┌─────────────────────────┐
                    │   GitHub Coding Agent   │
                    │      server.py          │
                    └────────────┬────────────┘
                                 │
                                 ▼
                    ┌─────────────────────────┐
                    │      Agent Orchestrator │
                    │                         │
                    │ Planner                 │
                    │ ↓                       │
                    │ Coder                   │
                    │ ↓                       │
                    │ Tester                  │
                    │ ↓                       │
                    │ Reviewer                │
                    └────────────┬────────────┘
                                 │
                    ┌────────────┼────────────┐
                    ▼            ▼            ▼
                 LLM Call      Tool Call    GitHub
                    │            │            │
                    └────────────┼────────────┘
                                 ▼
                    ┌─────────────────────────┐
                    │   Second Brain Layer    │
                    │                         │
                    │       Obsidian          │
                    │       Markdown          │
                    └────────────┬────────────┘
                                 │
                                 ▼
                    ┌─────────────────────────┐
                    │       Graph View        │
                    │                         │
                    │ Agent → Step → Tool     │
                    │   ↓       ↓             │
                    │ Model    Decision       │
                    │   ↓       ↓             │
                    │ Result ← Error          │
                    └─────────────────────────┘
```

---

## ✨ Features

- **Autonomous Issue to PR Pipeline**: Planner → Coder → Tester → Reviewer
- **Obsidian Knowledge Graph**: Every run, step, tool call, model invocation, decision, error, and result is formatted into connected Markdown files using Obsidian WikiLinks (`[[Node Name]]`).
- **Interactive Graph Visualization**: View nodes and edges directly in the Web UI dashboard or open the vault folder in Obsidian for native Graph View exploration.
- **Auto-Repair Loop**: Detects failed test runs and invokes repair iterations before PR creation.

---

## 📁 Obsidian Vault Structure

Notes are saved under `obsidian_vault/`:
- `00 - Index.md` — Central Hub note for the entire Second Brain.
- `Agents/` — Execution run notes (`Run_repo_issue_num.md`).
- `Steps/` — Workflow stage notes (`Step - Planner`, `Step - Coder`, `Step - Tester`, `Step - Reviewer`).
- `LLM_Calls/` — Model prompt/completion call records.
- `Tools/` — Tool execution nodes (`Tool - read_file`, `Tool - write_file`, `Tool - run_tests`, `Tool - git`, `Tool - gh_cli`).
- `Models/` — LLM model nodes (`Model - auto_best-free`).
- `Decisions/` — Solution approach and implementation strategy nodes.
- `Errors/` — Test failures and error trace nodes.
- `Results/` — Final and stage result nodes.
- `GitHub/` — Repositories, Issues, and Pull Requests nodes.

---

## 🚀 Quick Start

### 1. Environment Setup

```bash
cd Github-coding-agent
pip install -r requirements.txt
```

Set environment variables in `.env`:
```env
ANTHROPIC_BASE_URL=http://localhost:20128
ANTHROPIC_API_KEY=omniroute-secret-key
ANTHROPIC_MODEL=auto/best-free
AUTO_PR=true
MAX_REPAIR_ATTEMPTS=3
OBSIDIAN_VAULT_PATH=obsidian_vault
OBSIDIAN_ENABLED=true
```

### 2. Run Backend API Server

```bash
python server.py
```

### 3. Run Frontend Dashboard

```bash
cd frontend
npm install
npm run dev
```

Open the dashboard in your browser and click on the **🧠 Second Brain (Obsidian)** tab to explore the knowledge graph!