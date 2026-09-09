"""
FastAPI backend server for the Github Coding Agent UI.
Wraps agent.py functions into REST API endpoints with SSE streaming.
"""

import asyncio
import json
import os
import sys
import threading
import queue
import io
from contextlib import redirect_stdout
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

# Import agent functions
import agent

app = FastAPI(title="Github Coding Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# MODELS
# ============================================================

class SolveIssueRequest(BaseModel):
    repo: str
    issue_number: int

class MergePRRequest(BaseModel):
    repo: str
    pr_number: int
    merge_method: str = "merge"
    delete_branch: bool = True

class ConfigUpdateRequest(BaseModel):
    base_url: str | None = None
    api_key: str | None = None
    model: str | None = None
    auto_pr: bool | None = None
    max_repair_attempts: int | None = None
    obsidian_vault_path: str | None = None
    obsidian_enabled: bool | None = None


# ============================================================
# STATUS TRACKING
# ============================================================

active_jobs = {}


class JobStatus:
    def __init__(self):
        self.logs = []
        self.status = "pending"
        self.result = None
        self.error = None
        self.log_queue = queue.Queue()

    def add_log(self, message, log_type="info"):
        entry = {"message": message, "type": log_type}
        self.logs.append(entry)
        self.log_queue.put(entry)

    def to_dict(self):
        return {
            "status": self.status,
            "logs": self.logs,
            "result": self.result,
            "error": self.error,
        }


# ============================================================
# LOG CAPTURE
# ============================================================

class LogCapture(io.StringIO):
    """Captures print output and sends to job status."""

    def __init__(self, job: JobStatus):
        super().__init__()
        self.job = job
        self._buffer = ""

    def write(self, s):
        self._buffer += s
        while "\n" in self._buffer:
            line, self._buffer = self._buffer.split("\n", 1)
            if line.strip():
                log_type = "info"
                if "❌" in line or "failed" in line.lower() or "error" in line.lower():
                    log_type = "error"
                elif "✅" in line or "passed" in line.lower() or "success" in line.lower():
                    log_type = "success"
                elif "⚠️" in line or "warning" in line.lower():
                    log_type = "warning"
                elif "🧪" in line or "🔧" in line or "📥" in line or "🌿" in line:
                    log_type = "action"
                elif "===" in line:
                    log_type = "section"
                elif "🎉" in line or "🤖" in line:
                    log_type = "highlight"
                elif "🚀" in line or "🔀" in line or "📝" in line:
                    log_type = "action"
                self.job.add_log(line.strip(), log_type)
        return len(s)

    def flush(self):
        if self._buffer.strip():
            self.job.add_log(self._buffer.strip(), "info")
            self._buffer = ""


# ============================================================
# API ROUTES
# ============================================================

@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.get("/api/config")
async def get_config():
    return {
        "base_url": agent.BASE_URL,
        "model": agent.MODEL,
        "auto_pr": agent.AUTO_PR,
        "max_repair_attempts": agent.MAX_REPAIR_ATTEMPTS,
        "obsidian_vault_path": str(agent.brain.vault_path),
        "obsidian_enabled": agent.brain.enabled,
    }


@app.post("/api/config")
async def update_config(req: ConfigUpdateRequest):
    if req.base_url:
        agent.BASE_URL = req.base_url
        os.environ["ANTHROPIC_BASE_URL"] = req.base_url
    if req.api_key:
        agent.API_KEY = req.api_key
        os.environ["ANTHROPIC_API_KEY"] = req.api_key
    if req.model:
        agent.MODEL = req.model
        os.environ["ANTHROPIC_MODEL"] = req.model
    if req.auto_pr is not None:
        agent.AUTO_PR = req.auto_pr
        os.environ["AUTO_PR"] = str(req.auto_pr).lower()
    if req.max_repair_attempts is not None:
        agent.MAX_REPAIR_ATTEMPTS = req.max_repair_attempts
        os.environ["MAX_REPAIR_ATTEMPTS"] = str(req.max_repair_attempts)
    if req.obsidian_vault_path is not None:
        agent.OBSIDIAN_VAULT_PATH = req.obsidian_vault_path
        os.environ["OBSIDIAN_VAULT_PATH"] = req.obsidian_vault_path
        agent.brain.vault_path = Path(req.obsidian_vault_path)
    if req.obsidian_enabled is not None:
        agent.OBSIDIAN_ENABLED = req.obsidian_enabled
        os.environ["OBSIDIAN_ENABLED"] = str(req.obsidian_enabled).lower()
        agent.brain.enabled = req.obsidian_enabled

    # Reinitialize client & brain
    agent.client = agent.get_anthropic_client()
    agent.brain._ensure_folders()
    agent.brain.init_core_nodes()

    return {"status": "updated"}


@app.get("/api/obsidian/vault")
async def obsidian_vault_summary():
    return agent.brain.get_vault_summary()


@app.get("/api/obsidian/graph")
async def obsidian_graph():
    return agent.brain.get_graph_data()


@app.get("/api/github/user")
async def github_user():
    result = agent.get_github_user()
    return result


@app.get("/api/github/repos")
async def github_repos():
    repos = agent.get_user_repositories(limit=50)
    return {"repos": repos}


@app.get("/api/github/repos/{owner}/{repo}/issues")
async def repo_issues(owner: str, repo: str):
    full_repo = f"{owner}/{repo}"
    issues = agent.get_repo_issues(full_repo, limit=30)
    return {"issues": issues}


@app.post("/api/solve")
async def start_solve(req: SolveIssueRequest):
    job_id = f"{req.repo}#{req.issue_number}"

    if job_id in active_jobs and active_jobs[job_id].status == "running":
        raise HTTPException(400, "A job is already running for this issue")

    job = JobStatus()
    active_jobs[job_id] = job

    def run_solve():
        job.status = "running"
        job.add_log(f"Starting autonomous solve for {req.repo} #{req.issue_number}", "highlight")

        old_stdout = sys.stdout
        log_capture = LogCapture(job)

        try:
            sys.stdout = log_capture
            agent.solve_issue(req.repo, req.issue_number)
            log_capture.flush()
            job.status = "completed"
            job.result = {"message": f"Successfully processed issue #{req.issue_number}"}
            job.add_log("Workflow completed successfully!", "success")
        except Exception as exc:
            log_capture.flush()
            job.status = "failed"
            job.error = str(exc)
            job.add_log(f"Error: {str(exc)}", "error")
        finally:
            sys.stdout = old_stdout

    thread = threading.Thread(target=run_solve, daemon=True)
    thread.start()

    return {"job_id": job_id, "status": "started"}


@app.get("/api/solve/{job_id:path}/status")
async def solve_status(job_id: str):
    if job_id not in active_jobs:
        raise HTTPException(404, "Job not found")
    return active_jobs[job_id].to_dict()


@app.get("/api/solve/{job_id:path}/stream")
async def solve_stream(job_id: str):
    if job_id not in active_jobs:
        raise HTTPException(404, "Job not found")

    job = active_jobs[job_id]

    async def event_generator():
        # Send existing logs first
        for log in job.logs:
            yield {"data": json.dumps(log)}

        # Stream new logs
        while job.status == "running" or job.status == "pending":
            try:
                log = job.log_queue.get(timeout=0.5)
                yield {"data": json.dumps(log)}
            except queue.Empty:
                yield {"data": json.dumps({"message": "", "type": "heartbeat"})}
                await asyncio.sleep(0.3)

        # Send final status
        yield {
            "data": json.dumps({
                "message": f"Job {job.status}",
                "type": "final",
                "status": job.status,
                "result": job.result,
                "error": job.error,
            })
        }

    return EventSourceResponse(event_generator())


@app.post("/api/merge")
async def merge_pull_request(req: MergePRRequest):
    try:
        result = agent.merge_pr(
            req.repo,
            req.pr_number,
            merge_method=req.merge_method,
            delete_branch=req.delete_branch,
        )
        return {"status": "merged", "message": result}
    except Exception as exc:
        raise HTTPException(500, str(exc))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8787)
