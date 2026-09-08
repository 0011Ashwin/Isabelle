# Autonomous GitHub Coding Agent with Obsidian Second Brain

An autonomous AI coding agent system powered by **OmniRoute** and integrated with an **Obsidian Knowledge Graph** as a Second Brain. The project consists of a Python agent execution engine, a FastAPI backend server with SSE streaming, and a modern React dashboard UI.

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

- **Autonomous Issue to PR Pipeline**: Fully automated issue resolution flow:
  1. **Fetch Issue**: Retrieve issue metadata from GitHub via GitHub CLI (`gh`).
  2. **Workspace Setup**: Clone or update local repository workspace in `./workspaces/`.
  3. **Planning & Inspection**: OmniRoute analyzes issue requirements and selects relevant repository files.
  4. **Code Generation**: OmniRoute generates complete file modifications or new files.
  5. **Test Execution & Auto-Repair Loop**: Automatically detects test commands (`pytest`, `npm test`, custom test scripts) and iterates on fixes up to `MAX_REPAIR_ATTEMPTS` if tests fail.
  6. **Git Operations**: Automates branch creation (`fix/issue-<num>`), staging, committing, pushing, and GitHub Pull Request creation.
- **FastAPI REST API & Real-time Logs**: Exposes REST API endpoints and Server-Sent Events (SSE) log streaming for tracking agent workflow progress in real time.
- **React Web Dashboard**: Modern UI with repository browsing, issue management, agent progress tracking, and configuration controls.
- **Obsidian Knowledge Graph Integration**: Every run, step, tool call, model invocation, decision, error, and result is formatted into connected Markdown files using Obsidian WikiLinks (`[[Node Name]]`).
- **Interactive Graph Visualization**: View nodes and edges directly in the Web UI dashboard or open the vault folder in Obsidian for native Graph View exploration.

---

## 🛠️ Project Structure

```
.
├── agent.py               # Main autonomous agent CLI logic, LLM integration, Git/GH helpers & workflow
├── server.py              # FastAPI server wrapping agent functions into REST API endpoints & SSE streams
├── test_omniroute.py      # Test runner verifying OmniRoute integration & agent logic
├── requirements.txt       # Python dependencies (fastapi, uvicorn, sse-starlette, anthropic, python-dotenv, etc.)
├── pyproject.toml         # Python project configuration
├── .env.example           # Example environment configuration template
├── obsidian_vault/        # Obsidian Second Brain markdown graph output directory
└── frontend/              # React + Vite web dashboard application
    ├── src/
    │   ├── components/    # UI components (ConfigPanel, IssuePanel, Navbar, RepoPanel, WorkflowPanel, etc.)
    │   ├── App.jsx        # Main React dashboard layout and state management
    │   └── main.jsx       # Frontend application entry point
    ├── package.json       # Frontend dependencies and scripts
    └── vite.config.js     # Vite configuration
```

---

## ⚙️ Environment Configuration

Copy `.env.example` to `.env` in the root directory and configure the environment variables:

| Variable | Default Value | Description |
| --- | --- | --- |
| `ANTHROPIC_BASE_URL` | `http://localhost:20128` | API base URL for OmniRoute or Anthropic-compatible LLM endpoint |
| `ANTHROPIC_API_KEY` | `omniroute-secret-key` | API authorization key for OmniRoute/LLM provider |
| `ANTHROPIC_MODEL` | `auto/best-free` | Model identifier to use for planning, coding, and repair tasks |
| `AUTO_PR` | `true` | When `true`, pushes branch and opens Pull Request on GitHub when tests pass |
| `MAX_REPAIR_ATTEMPTS` | `3` | Maximum automatic code repair attempts if tests fail |
| `MAX_FILE_SIZE` | `150000` | Maximum file size in bytes to include in context reading |
| `OBSIDIAN_VAULT_PATH` | `obsidian_vault` | Directory path where Obsidian graph nodes are saved |
| `OBSIDIAN_ENABLED` | `true` | Enable logging agent steps and outputs to Obsidian markdown notes |

---

## 🚀 Getting Started

### Prerequisites

- **Python**: 3.10+
- **Node.js**: 18+ and `npm`
- **GitHub CLI**: `gh` CLI tool installed and authenticated (`gh auth login`)
- **Git**: Installed and configured locally

### 1. Backend & Agent Setup

Install Python dependencies:

```bash
pip install -r requirements.txt
```

Verify your environment configuration in `.env`, then run the backend server:

```bash
python server.py
```

The FastAPI server will start at `http://0.0.0.0:8787`.

Alternatively, you can run the agent CLI directly:

```bash
python agent.py
```

### 2. Frontend Setup

In a separate terminal, navigate to the `frontend` directory and install dependencies:

```bash
cd frontend
npm install
```

Start the Vite development server:

```bash
npm run dev
```

Open your browser at `http://localhost:5173` to access the interactive dashboard.

---

## 📡 REST API Reference

The backend server (`server.py`) provides the following endpoints:

### Health & Config
- `GET /api/health` — Check API server health status.
- `GET /api/config` — Retrieve current agent configuration settings (`base_url`, `model`, `auto_pr`, `max_repair_attempts`).
- `POST /api/config` — Update active agent configuration at runtime.
  - Body: `{ "base_url": "...", "api_key": "...", "model": "...", "auto_pr": true, "max_repair_attempts": 3 }`

### GitHub Integration
- `GET /api/github/user` — Get authenticated GitHub user details via GitHub CLI.
- `GET /api/github/repos` — Fetch user accessible repositories.
- `GET /api/github/repos/{owner}/{repo}/issues` — Fetch open issues for specified repository.

### Workflow Execution
- `POST /api/solve` — Trigger autonomous issue solving job for a repository issue.
  - Body: `{ "repo": "owner/repo", "issue_number": 123 }`
  - Response: `{ "job_id": "owner/repo#123", "status": "started" }`
- `GET /api/solve/{job_id}/status` — Retrieve current job status and full execution logs.
- `GET /api/solve/{job_id}/stream` — Server-Sent Events (SSE) streaming endpoint for live logs.

### Pull Requests
- `POST /api/merge` — Merge an open Pull Request on GitHub.
  - Body: `{ "repo": "owner/repo", "pr_number": 45, "merge_method": "merge", "delete_branch": true }`

---

## 📁 Obsidian Vault Structure

Notes are dynamically created under `obsidian_vault/`:
- `00 - Index.md` — Central Hub note for the entire Second Brain graph.
- `Agents/` — Execution run notes (e.g., `Run_repo_issue_num.md`).
- `Steps/` — Workflow stage notes (`Step - Planner`, `Step - Coder`, `Step - Tester`, `Step - Reviewer`).
- `LLM_Calls/` — Model prompt and completion call records.
- `Tools/` — Tool execution nodes (`Tool - read_file`, `Tool - write_file`, `Tool - run_tests`, `Tool - git`, `Tool - gh_cli`).
- `Models/` — LLM model nodes (`Model - auto_best-free`).
- `Decisions/` — Solution approach and implementation strategy nodes.
- `Errors/` — Test failures and error trace nodes.
- `Results/` — Final output and stage result nodes.
- `GitHub/` — Repositories, Issues, and Pull Requests nodes.

---

## 🧪 Testing

To run the repository tests:

```bash
python test_omniroute.py
```

or using `pytest`:

```bash
pytest
```