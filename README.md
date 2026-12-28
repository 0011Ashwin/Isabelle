# Autonomous GitHub Coding Agent with Obsidian Second Brain (Side-Kick Agent)

An autonomous AI coding agent system powered by **OmniRoute** and integrated with an **Obsidian Knowledge Graph** as aa Second Brain. Developed by **Ashwin
 Mehta**.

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
- **FreeLLMAPI Integration**: Powered by the local OpenAI-compatible router through its `/v1` API.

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
- FreeLLMAPI running locally (default: `http://127.0.0.1:31415`)

### 2. Environment Configuration

Create a `.env` file in the root directory:

```env
Free_LLM_BASE_URL=http://127.0.0.1:31415/v1
Free_LLM_API_KEY=your-freellmapi-key
Free_LLM_MODEL=auto
# ANTHROPIC_* names remain supported as backward-compatible aliases.
AUTO_PR=true
MAX_REPAIR_ATTEMPTS=3
OBSIDIAN_VAULT_PATH=obsidian_vault
OBSIDIAN_ENABLED=true
LLM_TRACE_ENABLED=true
LLM_TRACE_DIR=obsidian_vault/LLM_Calls
LANGCHAIN_API_KEY=your-langsmith-key
LANGCHAIN_TRACING_V2=true
LANGSMITH_TRACING=true
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_PROJECT=Isabelle
```

### 3. Backend Setup & Run

```bash
# Install Python dependencies
pip install -r requirements.txt

# Start FastAPI server (runs on port 8787)
python server.py
```

If Isabelle is already running on port `8787`, running `python server.py`
again now reports that the existing server is being used instead of showing a
bind error. To intentionally use another port, set `ISABELLE_PORT` first.

Every FreeLLMAPI request and response is recorded as a separate local JSONL
entry under `obsidian_vault/LLM_Calls/model_calls.jsonl` and, when LangSmith
credentials are configured, as an `llm` run in the `Isabelle` project. The
dashboard/API can read recent records from `GET /api/llm/traces`. Isabelle
creates a repository understanding snapshot before issue planning and supports
code, DOCX, PPTX, and PDF generation.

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
