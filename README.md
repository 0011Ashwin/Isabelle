# Isabelle - Autonomous GitHub Coding Agent

Isabelle is a GitHub issue-to-pull-request coding agent powered by an
OpenAI-compatible LLM router. It combines a Python agent, FastAPI backend,
React dashboard, LangSmith tracing, and an Obsidian knowledge graph.

## Architecture

```text
GitHub issue
    |
    v
Planner -> Coder -> Tester / Auto-repair -> Reviewer -> Pull request
    |             |                       |
    +-------------+-----------------------+
                  |
        LangSmith + Obsidian
```

The Planner gathers repository context and proposes a change. The Coder applies
the generated patch, the Tester runs the repository's detected test command,
and the Reviewer prepares a pull request when the workflow is configured to do
so. Failed tests can enter a bounded repair loop.

## Features

- **Issue-to-PR workflow:** fetch an issue, prepare a repository workspace,
  inspect relevant files, plan and implement a fix, run tests, and prepare a
  pull request.
- **FastAPI and SSE:** expose the backend API and stream workflow logs to the
  dashboard.
- **React dashboard:** browse repositories and issues, launch or cancel a
  workflow, manage configuration, and inspect the Obsidian graph.
- **LLM integration:** use FreeLLMAPI through its OpenAI-compatible `/v1` API.
- **Tracing:** save model request and response records locally as JSONL and
  send completed LLM runs to LangSmith when configured.
- **Obsidian second brain:** store interconnected run, step, model, decision,
  error, and result notes in Markdown.
- **Document generation:** create DOCX, PPTX, and PDF exports. Drafting a PPT
  from an issue is a separate action; it does not modify repository files or
  run the coding/test pipeline.

## Project layout

```text
.
├── agent.py                 # Agent workflow, GitHub and test helpers
├── server.py                # FastAPI routes and SSE job streaming
├── obsidian.py              # Obsidian note and graph support
├── tracing.py               # Local JSONL and LangSmith model tracing
├── generators/              # Code, document, PDF, and presentation generation
├── obsidian_vault/           # Generated Markdown knowledge graph
├── exports/                  # Generated presentation and report files
└── frontend/                 # React + Vite dashboard
```

## Prerequisites

- Python 3.10 or later
- Node.js 18 or later and npm
- GitHub CLI (`gh`), authenticated with `gh auth login`
- FreeLLMAPI or another compatible router, defaulting to
  `http://127.0.0.1:31415`

## Configuration

Copy `.env.example` to `.env` and set values appropriate for your environment.
Never commit `.env` or paste API keys into issues, prompts, or screenshots.

| Variable | Purpose |
| --- | --- |
| `Free_LLM_BASE_URL` | OpenAI-compatible API URL, for example `http://127.0.0.1:31415/v1` |
| `Free_LLM_API_KEY` | Router API key |
| `Free_LLM_MODEL` | Model or router alias |
| `AUTO_PR` | Whether a successful workflow should push changes and open a PR |
| `MAX_REPAIR_ATTEMPTS` | Maximum test-repair attempts |
| `OBSIDIAN_ENABLED` | Enable Obsidian note generation |
| `OBSIDIAN_VAULT_PATH` | Vault directory |
| `LLM_TRACE_ENABLED` | Enable model-call tracing |
| `LLM_TRACE_DIR` | Local JSONL trace directory |
| `LANGCHAIN_API_KEY` | Optional LangSmith API key |
| `LANGCHAIN_ENDPOINT` | LangSmith API endpoint |
| `LANGSMITH_PROJECT` | LangSmith project name; defaults to `Isabelle` |

`ANTHROPIC_*` environment variables remain supported as backward-compatible
aliases for the LLM URL, key, and model.

## Run locally

### Backend

```bash
pip install -r requirements.txt
python server.py
```

The backend listens on port `8787` by default. Set `ISABELLE_PORT` to use a
different port. If Isabelle is already running on the selected port, a second
launch detects and reuses the existing instance.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The development dashboard is available at `http://localhost:5173`. Set
`VITE_API_BASE_URL` when the backend is not at the default
`http://localhost:8787/api`.

## API overview

The FastAPI server provides:

| Area | Routes |
| --- | --- |
| Health/config | `GET /api/health`, `GET /api/config`, `POST /api/config` |
| GitHub | `GET /api/github/user`, `GET /api/github/repos`, repository issue listing |
| Workflow | `POST /api/solve`, job status, cancellation, and SSE log streaming |
| Code tools | `POST /api/code/generate`, `/api/code/refactor`, `/api/code/synthesize-tests`, `/api/code/review` |
| Issue tools | `POST /api/github/issues/triage`, `/api/github/issues/draft-pr` |
| Exports | `POST /api/generate/ppt`, `/api/generate/doc`, `/api/generate/pdf`, `GET /api/exports`, `GET /api/download/{filename}` |
| Obsidian | `GET /api/obsidian/vault`, `GET /api/obsidian/graph` |
| LLM traces | `GET /api/llm/traces` |
| Pull requests | `POST /api/merge` |

`POST /api/generate/ppt` creates a presentation draft from issue metadata. It
does not launch `/api/solve`, run repository tests, or create a branch or PR.

## Testing and tracing

Run the focused local tests with:

```bash
python -m unittest test_tracing.py
```

To check the configured FreeLLMAPI connection, run:

```bash
python test_free_llmapi.py
```

That connection check requires the router to be running and its environment
variables to be configured.

Model calls are recorded in
`obsidian_vault/LLM_Calls/model_calls.jsonl`. When LangSmith credentials are
configured, each completed call is also sent to the configured LangSmith
project. The dashboard can retrieve recent local records from
`GET /api/llm/traces`.

## Obsidian vault

Open `obsidian_vault/` in Obsidian Desktop to use its native graph view, or
select **Second Brain (Obsidian)** in the web dashboard. Isabelle creates notes
under folders such as `Agents/`, `Steps/`, `LLM_Calls/`, `Tools/`, `Decisions/`,
`Errors/`, `Results/`, and `GitHub/`.
