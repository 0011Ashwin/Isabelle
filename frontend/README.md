# Autonomous GitHub Coding Agent - Frontend Dashboard

A modern React application built with Vite that provides an interactive
dashboard for the Autonomous GitHub Coding Agent. It reads the backend URL
from `VITE_API_BASE_URL`; copy `.env.example` to `.env.local` and set the URL
to match the backend's `ISABELLE_PORT`.

---

## ✨ Features

- **GitHub Repository & Issue Browser**: View accessible repositories and list open issues.
- **Autonomous Workflow Trigger**: Launch the AI agent on selected GitHub issues with a single click.
- **Real-Time Log Stream**: Live streaming of agent execution progress, planning steps, test execution, and Git PR creation via Server-Sent Events (SSE).
- **Configuration Manager**: Dynamically adjust OmniRoute endpoint URL, API keys, model parameters, repair limits, and PR creation preferences.
- **Interactive Graph Visualizer**: Explore the Obsidian Second Brain knowledge graph directly inside the web UI.

---

## 🛠️ Project Structure

```
frontend/
├── public/                 # Static assets (favicon, SVG icons)
├── src/
│   ├── components/
│   │   ├── ConfigPanel.jsx      # Settings panel for agent API & model config
│   │   ├── IssuePanel.jsx       # Displays list of issues for selected repository
│   │   ├── Navbar.jsx           # Application header navigation and user status
│   │   ├── RepoPanel.jsx        # Repository list selector
│   │   ├── VectorBackground.jsx # Animated background UI elements
│   │   └── WorkflowPanel.jsx    # Real-time execution logs & SSE output viewer
│   ├── App.jsx             # Main layout, tab management, and state logic
│   ├── App.css             # Main styling rules
│   ├── index.css           # Global CSS and layout styling
│   └── main.jsx            # Entry point initializing React root
├── package.json            # Node.js dependencies and scripts
└── vite.config.js          # Vite build and dev server configuration
```

---

## 🚀 Getting Started

### Prerequisites

- Node.js version 18.0 or higher
- `npm` package manager
- Running backend server (`server.py`) at `http://localhost:8787`

### Setup & Run

1. **Install Dependencies**:

   ```bash
   npm install
   ```

2. **Development Server**:

   Start local development server with Hot Module Replacement (HMR):

   ```bash
   npm run dev
   ```

   The dashboard will be accessible at `http://localhost:5173`.

3. **Build for Production**:

   Bundle the application for production deployment:

   ```bash
   npm run build
   ```

   The production build artifacts will be generated in the `dist/` directory.

4. **Preview Production Build**:

   ```bash
   npm run preview
   ```

5. **Linting**:

   Run Oxlint code quality checks:

   ```bash
   npm run lint
   ```

---

## 🔌 API Integration

The frontend communicates with the FastAPI backend (`server.py`) operating on port `8787`. Standard endpoints consumed include:

- `/api/config` for reading/updating system options
- `/api/github/*` for repository and issue data
- `/api/solve` for queuing agent jobs
- `/api/solve/{job_id}/stream` via EventSource for streaming real-time logs
- `/api/merge` for merging created Pull Requests