# Autonomous GitHub Coding Agent with Obsidian Second Brain (Side-Kick Agent)

An autonomous AI coding agent system powered by **OmniRoute** and integrated with an **Obsidian Knowledge Graph** as a Second Brain. Developed by **Ashwin Mehta**.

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

## ✨ Key Features

- **Autonomous Issue-to-PR Pipeline**: Automated stage orchestrator running Planner → Coder → Tester → Reviewer.
- **Obsidian Second Brain Knowledge Graph**: Every run, workflow step, tool call, model invocation, decision, error trace, and PR creation is stored as connected Markdown notes using Obsidian WikiLinks (`[[Node Name]]`).
- **Interactive 2D Graph Visualizer**: Built-in HTML5 Canvas visualization in the React dashboard for inspecting vault nodes, edges, and connections.
- **Auto-Repair Loop**: Automatically captures test execution failures and performs iterative self-healing code repairs up to `MAX_REPAIR_ATTEMPTS`.
- **FastAPI & SSE Streaming Backend**: Real-time server streaming agent log events via Server-Sent Events to the web dashboard.
- **OmniRoute LLM Integration**: Powered by local/remote LLM endpoints (`auto/best-free`) via standard OpenAI/Anthropic SDK interfaces.

---

## 📁 Repository Structure

```
Github-coding-agent/
├── agent.py                 # Core 12-step autonomous coding agent workflow & prompt logic
├── server.py                # FastAPI server, CORS middleware & SSE streaming endpoints
├── obsidian.py              # Obsidian Second Brain Markdown note generator & graph parser
├── requirements.txt         # Backend Python dependencies
├── pyproject.toml           # Project metadata and configuration
├── update-suggestion.txt    # Recommended UI and feature roadmap suggestions
├── obsidian_vault/          # Markdown Knowledge Graph vault
│   ├── 00 - Index.md        # Main Second Brain entry hub
│   ├── Agents/              # Run execution nodes
│   ├── Steps/               # Stage workflow nodes (Planner, Coder, Tester, Reviewer)
│   ├── LLM_Calls/           # Prompt & completion call records
│   ├── Tools/               # Tool execution nodes
│   ├── Models/              # LLM engine notes
│   ├── Decisions/           # Architectural approach nodes
│   ├── Errors/              # Test failures and error traces
│   ├── Results/             # Final and stage result nodes
│   └── GitHub/              # Repositories, Issues, and PR nodes
└── frontend/                # React 19 + Vite dashboard
    ├── src/
    │   ├── components/      # UI components (Navbar, RepoPanel, IssuePanel, WorkflowPanel, ObsidianGraphPanel)
    │   ├── App.jsx          # Dashboard application hub
    │   └── App.css          # Glassmorphism dark theme styles
    └── package.json
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites

- Python 3.10+
- Node.js 18+ & npm
- GitHub CLI (`gh`) logged in with `gh auth login`
- OmniRoute or Anthropic API compatible proxy server running locally (default: `http://localhost:20128`)

### 2. Environment Configuration

Create a `.env` file in the root directory:

```env
ANTHROPIC_BASE_URL=http://localhost:20128
ANTHROPIC_API_KEY=omniroute-secret-key
ANTHROPIC_MODEL=auto/best-free
AUTO_PR=true
MAX_REPAIR_ATTEMPTS=3
OBSIDIAN_VAULT_PATH=obsidian_vault
OBSIDIAN_ENABLED=true
```

### 3. Backend Setup & Run

```bash
# Install Python dependencies
pip install -r requirements.txt

# Start FastAPI server (runs on port 8787)
python server.py
```

### 4. Frontend Setup & Run

```bash
cd frontend

# Install Node dependencies
npm install

# Start Vite dev server (runs on http://localhost:5173)
npm run dev
```

---

## 🧠 Obsidian Second Brain Integration

Open the `obsidian_vault` directory in **Obsidian Desktop** to view the native graph view, or navigate to the **🧠 Second Brain (Obsidian)** tab inside the React Web UI to explore nodes interactively!
