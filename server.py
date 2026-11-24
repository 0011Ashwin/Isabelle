"""
FastAPI backend server for Isabelle (GitHub Coding Agent).
Supercharged with:
- Autonomous 4-Stage Coding Agent (FreeLLMAPI + Pytest Repair + PR Creation)
- PowerPoint Presentation Generator (.pptx)
- Microsoft Word Technical Report Generator (.docx)
- Multi-File Deep Code Generation & Scaffolding Engine
- Automated Code Refactoring & Security Review Engine
- Exhaustive Test Suite Synthesizer
- Autonomous GitHub Issue Triage & Creator
- SSE Log Streaming & Obsidian Second Brain Vault
"""

import asyncio
import json
import os
import sys
import threading
import queue
import io
import socket
import subprocess
import traceback
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

# Import core agent and generator modules
import agent
from generators.presentation_gen import generate_issue_presentation, PresentationBuilder, EXPORT_DIR
from generators.document_gen import generate_issue_doc, DocumentBuilder
from generators.pdf_gen import generate_issue_pdf
import generators.code_engine as code_engine

app = FastAPI(
    title="Isabelle Coding Agent",
    description="Supercharged Autonomous GitHub Engineering Agent",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# PYDANTIC REQUEST MODELS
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
    llm_trace_enabled: bool | None = None

# Presentation & Document Models
class GeneratePPTRequest(BaseModel):
    repo: str | None = None
    issue_number: int | None = None
    title: str | None = None
    subtitle: str | None = None
    custom_topic: str | None = None

class GenerateDocRequest(BaseModel):
    repo: str | None = None
    issue_number: int | None = None
    title: str | None = None
    subtitle: str | None = None
    custom_spec: str | None = None

# Code Engine Models
class CodeGenerateRequest(BaseModel):
    prompt: str
    tech_stack: str = "Python / FastAPI"
    project_name: str = "isabelle_project"
    context: str = ""

class CodeRefactorRequest(BaseModel):
    code: str
    instructions: str = "Modernize, add type hints, improve error handling and clean architecture"
    language: str = "python"

class TestSynthesizeRequest(BaseModel):
    code: str
    language: str = "python"
    framework: str = "pytest"
    context: str = ""

class CodeReviewRequest(BaseModel):
    code: str
    language: str = "python"
    context: str = ""

# GitHub Issue Intelligence Models
class IssueTriageRequest(BaseModel):
    repo: str | None = None
    issue_number: int | None = None
    title: str | None = None
    body: str | None = None
    labels: list[str] = []

class CreateIssueRequest(BaseModel):
    repo: str
    title: str
    body: str
    labels: list[str] = []

class DraftPRRequest(BaseModel):
    repo: str
    issue_number: int
    changes_summary: str | None = None


# ============================================================
# STATUS TRACKING & LOG CAPTURE
# ============================================================

active_jobs = {}

# Set of job_ids whose running thread has been asked to stop.
# The agent checks this set between pipeline stages and bails out early.
cancelled_jobs = set()


class JobStatus:
    def __init__(self):
        self.logs = []
        self.status = "pending"
        self.result = None
        self.error = None
        self.cancelled = False
        self.log_queue = queue.Queue()

    def add_log(self, message, log_type="info"):
        entry = {"message": message, "type": log_type, "timestamp": datetime.now().isoformat()}
        self.logs.append(entry)
        self.log_queue.put(entry)

    def to_dict(self):
        return {
            "status": self.status,
            "logs": self.logs,
            "result": self.result,
            "error": self.error,
        }


class LogCapture(io.StringIO):
    """Captures print output and translates into typed SSE log stream."""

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
# API ROUTES: SYSTEM & CONFIG
# ============================================================

@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "agent": "Isabelle",
        "version": "2.0.0",
        "features": ["code_generation", "ppt_export", "docx_export", "pdf_export", "issue_triage", "obsidian_vault", "langsmith_tracing"]
    }


@app.get("/api/config")
async def get_config():
    return {
        "base_url": agent.BASE_URL,
        "model": agent.MODEL,
        "auto_pr": agent.AUTO_PR,
        "max_repair_attempts": agent.MAX_REPAIR_ATTEMPTS,
        "obsidian_vault_path": str(agent.brain.vault_path),
        "obsidian_enabled": agent.brain.enabled,
        "llm_trace_enabled": agent.LLM_TRACE_ENABLED,
        "langsmith_project": os.getenv("LANGSMITH_PROJECT", "Isabelle"),
    }


def _persist_env(updates):
    """
    Persist configuration updates back to the .env file so settings survive
    server restarts. Only the keys we actually manage are rewritten.
    """
    env_path = Path(".env")
    lines = []
    if env_path.exists():
        lines = env_path.read_text(encoding="utf-8").splitlines()

    # Map config keys to env var names
    key_map = {
        "base_url": "Free_LLM_BASE_URL",
        "api_key": "Free_LLM_API_KEY",
        "model": "Free_LLM_MODEL",
        "auto_pr": "AUTO_PR",
        "max_repair_attempts": "MAX_REPAIR_ATTEMPTS",
        "obsidian_vault_path": "OBSIDIAN_VAULT_PATH",
        "obsidian_enabled": "OBSIDIAN_ENABLED",
        "llm_trace_enabled": "LLM_TRACE_ENABLED",
    }

    written = set()
    new_lines = []
    for line in lines:
        stripped = line.strip()
        if stripped and not stripped.startswith("#") and "=" in stripped:
            existing_key = stripped.split("=", 1)[0].strip()
            if existing_key in key_map.values():
                # Replace the value for this key if we have an update for it
                for config_key, env_key in key_map.items():
                    if env_key == existing_key and config_key in updates:
                        new_lines.append(f"{env_key}={updates[config_key]}")
                        written.add(env_key)
                        break
                else:
                    new_lines.append(line)
                continue
        new_lines.append(line)

    # Append any keys that were not already present
    for config_key, env_key in key_map.items():
        if config_key in updates and env_key not in written:
            new_lines.append(f"{env_key}={updates[config_key]}")

    env_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")


@app.post("/api/config")
async def update_config(req: ConfigUpdateRequest):
    updates = {}
    connection_changed = False
    if req.base_url:
        agent.BASE_URL = req.base_url
        os.environ["Free_LLM_BASE_URL"] = req.base_url
        os.environ["ANTHROPIC_BASE_URL"] = req.base_url
        updates["base_url"] = req.base_url
        connection_changed = True
    if req.api_key:
        agent.API_KEY = req.api_key
        os.environ["Free_LLM_API_KEY"] = req.api_key
        os.environ["ANTHROPIC_API_KEY"] = req.api_key
        updates["api_key"] = req.api_key
        connection_changed = True
    if req.model:
        agent.MODEL = req.model
        os.environ["Free_LLM_MODEL"] = req.model
        os.environ["ANTHROPIC_MODEL"] = req.model
        updates["model"] = req.model
    if req.auto_pr is not None:
        agent.AUTO_PR = req.auto_pr
        os.environ["AUTO_PR"] = str(req.auto_pr).lower()
        updates["auto_pr"] = str(req.auto_pr).lower()
    if req.max_repair_attempts is not None:
        agent.MAX_REPAIR_ATTEMPTS = req.max_repair_attempts
        os.environ["MAX_REPAIR_ATTEMPTS"] = str(req.max_repair_attempts)
        updates["max_repair_attempts"] = str(req.max_repair_attempts)
    if req.obsidian_vault_path is not None:
        agent.OBSIDIAN_VAULT_PATH = req.obsidian_vault_path
        os.environ["OBSIDIAN_VAULT_PATH"] = req.obsidian_vault_path
        updates["obsidian_vault_path"] = req.obsidian_vault_path
        agent.brain.vault_path = Path(req.obsidian_vault_path)
    if req.obsidian_enabled is not None:
        agent.OBSIDIAN_ENABLED = req.obsidian_enabled
        os.environ["OBSIDIAN_ENABLED"] = str(req.obsidian_enabled).lower()
        updates["obsidian_enabled"] = str(req.obsidian_enabled).lower()
        agent.brain.enabled = req.obsidian_enabled
    if req.llm_trace_enabled is not None:
        agent.LLM_TRACE_ENABLED = req.llm_trace_enabled
        os.environ["LLM_TRACE_ENABLED"] = str(req.llm_trace_enabled).lower()
        updates["llm_trace_enabled"] = str(req.llm_trace_enabled).lower()

    # Persist to .env so settings survive restarts
    if updates:
        _persist_env(updates)
        if connection_changed:
            agent.client = agent.get_llm_client(agent.BASE_URL, agent.API_KEY)

    # Reinitialize the Obsidian brain after configuration changes.
    agent.brain._ensure_folders()
    agent.brain.init_core_nodes()

    return {"status": "updated", "persisted": list(updates.keys())}


@app.get("/api/llm/traces")
async def llm_traces(limit: int = 50):
    """Return each recent FreeLLMAPI response as a separate trace record."""
    return {"traces": agent.recent_calls(limit)}


# ============================================================
# API ROUTES: OBSIDIAN SECOND BRAIN
# ============================================================

@app.get("/api/obsidian/vault")
async def obsidian_vault_summary():
    return agent.brain.get_vault_summary()


@app.get("/api/obsidian/graph")
async def obsidian_graph():
    return agent.brain.get_graph_data()


# ============================================================
# API ROUTES: GITHUB INTEGRATION
# ============================================================

@app.get("/api/github/user")
async def github_user():
    return agent.get_github_user()


@app.get("/api/github/repos")
async def github_repos():
    repos = agent.get_user_repositories(limit=50)
    return {"repos": repos}


@app.get("/api/github/repos/{owner}/{repo}/issues")
async def repo_issues(owner: str, repo: str):
    full_repo = f"{owner}/{repo}"
    issues = agent.get_repo_issues(full_repo, limit=50)
    return {"issues": issues}


@app.post("/api/github/issues/create")
async def create_issue_endpoint(req: CreateIssueRequest):
    """
    Create a new issue on GitHub using gh CLI.
    """
    cmd = ["gh", "issue", "create", "--repo", req.repo, "--title", req.title, "--body", req.body]
    if req.labels:
        cmd.extend(["--label", ",".join(req.labels)])

    try:
        res = subprocess.run(cmd, capture_output=True, text=True, cwd=str(agent.BASE_PROJECT_PATH))
        if res.returncode != 0:
            raise HTTPException(500, f"Failed to create GitHub issue: {res.stderr}")

        issue_url = res.stdout.strip()
        # Parse issue number from url if available
        issue_num = issue_url.split('/')[-1] if '/' in issue_url else "1"
        return {
            "status": "created",
            "url": issue_url,
            "number": issue_num,
            "message": f"Issue created successfully: {issue_url}"
        }
    except Exception as exc:
        raise HTTPException(500, str(exc))


@app.post("/api/github/issues/triage")
async def triage_issue_endpoint(req: IssueTriageRequest):
    """
    Autonomous deep triage: complexity scoring, root cause hypothesis, and solution roadmap.
    """
    title = req.title or ""
    body = req.body or ""
    labels = req.labels

    if req.repo and req.issue_number and (not title or not body):
        try:
            issue_raw = agent.get_issue(req.repo, req.issue_number)
            title = issue_raw.get("title", title)
            body = issue_raw.get("body", body)
            if not labels:
                labels = [l.get("name") if isinstance(l, dict) else str(l) for l in issue_raw.get("labels", [])]
        except Exception:
            pass

    if not title:
        raise HTTPException(400, "Issue title or valid repo + issue_number required for triage.")

    triage_result = code_engine.triage_github_issue(
        issue_title=title,
        issue_body=body,
        labels=labels,
        repo_context=req.repo or "Standard Codebase"
    )

    return triage_result


@app.post("/api/github/issues/draft-pr")
async def draft_pr_endpoint(req: DraftPRRequest):
    """
    Generate production-grade PR title, body, checklist, and release notes.
    """
    issue_data = {}
    if req.repo and req.issue_number:
        try:
            issue_data = agent.get_issue(req.repo, req.issue_number)
        except Exception:
            pass

    title = issue_data.get("title", f"Fix issue #{req.issue_number}")
    body = issue_data.get("body", "")

    prompt = f"""
You are Isabelle's Principal Release Engineer.
Draft a comprehensive, production-ready GitHub Pull Request description for Issue #{req.issue_number}:

Issue Title: {title}
Issue Context: {body}
Changes Summary: {req.changes_summary or 'Resolved boundary condition errors, added regression tests, and audited type safety.'}

Include:
- Summary of changes
- Root Cause Analysis
- Verification & Test Proof (Pytest results)
- Checklist for Reviewers
- Rollback plan
"""
    pr_text = agent.call_llm_with_retry(prompt, max_tokens=3000)
    return {
        "pr_title": f"fix({req.repo.split('/')[-1]}): resolve #{req.issue_number} - {title}",
        "pr_body": pr_text,
    }


# ============================================================
# API ROUTES: PRESENTATION & DOCUMENT GENERATION
# ============================================================

@app.post("/api/generate/ppt")
async def generate_ppt_endpoint(req: GeneratePPTRequest):
    """
    Generate professional Google-styled PowerPoint presentation (.pptx).
    """
    try:
        issue_data = {}
        if req.repo and req.issue_number:
            try:
                issue_data = agent.get_issue(req.repo, req.issue_number)
            except Exception:
                pass

        if not issue_data:
            issue_data = {
                "number": req.issue_number or 1,
                "title": req.title or req.custom_topic or "Technical Architecture Overview",
                "body": req.subtitle or "Autonomous analysis and architecture presentation generated by Isabelle.",
                "author": "Isabelle Agent",
                "labels": ["architecture", "feature"]
            }

        saved_path = generate_issue_presentation(
            issue_data=issue_data,
            repo_name=req.repo or "",
            plan_data={"approach": req.custom_topic or "Autonomous architectural resolution"},
        )

        filename = os.path.basename(saved_path)
        return {
            "status": "success",
            "filename": filename,
            "download_url": f"/api/download/{filename}",
            "file_size": os.path.getsize(saved_path),
            "generated_at": datetime.now().isoformat(),
        }
    except Exception as exc:
        raise HTTPException(500, f"Failed to generate presentation: {str(exc)}")


@app.post("/api/generate/doc")
async def generate_doc_endpoint(req: GenerateDocRequest):
    """
    Generate professional Google-styled Microsoft Word technical report (.docx).
    """
    try:
        issue_data = {}
        if req.repo and req.issue_number:
            try:
                issue_data = agent.get_issue(req.repo, req.issue_number)
            except Exception:
                pass

        if not issue_data:
            issue_data = {
                "number": req.issue_number or 1,
                "title": req.title or "Technical Specification & Architecture Report",
                "body": req.custom_spec or req.subtitle or "Comprehensive engineering specification generated by Isabelle.",
                "author": "Isabelle Agent",
                "labels": ["specification", "engineering"]
            }

        saved_path = generate_issue_doc(
            issue_data=issue_data,
            repo_name=req.repo or "",
            plan_data={"approach": req.custom_spec or "Modular clean architecture implementation"},
        )

        filename = os.path.basename(saved_path)
        return {
            "status": "success",
            "filename": filename,
            "download_url": f"/api/download/{filename}",
            "file_size": os.path.getsize(saved_path),
            "generated_at": datetime.now().isoformat(),
        }
    except Exception as exc:
        raise HTTPException(500, f"Failed to generate document: {str(exc)}")


@app.post("/api/generate/pdf")
async def generate_pdf_endpoint(req: GenerateDocRequest):
    """Generate a PDF technical report from an issue or custom specification."""
    try:
        issue_data = {}
        if req.repo and req.issue_number:
            try:
                issue_data = agent.get_issue(req.repo, req.issue_number)
            except Exception:
                pass
        if not issue_data:
            issue_data = {
                "number": req.issue_number or 1,
                "title": req.title or "Technical Resolution Report",
                "body": req.custom_spec or req.subtitle or "Report generated by Isabelle.",
            }
        saved_path = generate_issue_pdf(
            issue_data=issue_data,
            repo_name=req.repo or "",
            plan_data={"approach": req.custom_spec or "Repository-aware engineering report"},
        )
        filename = os.path.basename(saved_path)
        return {
            "status": "success",
            "filename": filename,
            "download_url": f"/api/download/{filename}",
            "file_size": os.path.getsize(saved_path),
            "generated_at": datetime.now().isoformat(),
        }
    except Exception as exc:
        raise HTTPException(500, f"Failed to generate PDF: {str(exc)}")


@app.get("/api/download/{filename}")
async def download_file_endpoint(filename: str):
    """
    Secure file download endpoint for generated docs and presentations.
    """
    # Sanitize filename
    clean_filename = os.path.basename(filename)
    file_path = EXPORT_DIR / clean_filename

    if not file_path.exists():
        raise HTTPException(404, f"File {clean_filename} not found.")

    media_type = (
        "application/vnd.openxmlformats-officedocument.presentationml.presentation"
        if filename.endswith(".pptx")
        else "application/pdf"
        if filename.endswith(".pdf")
        else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )

    return FileResponse(
        path=str(file_path),
        filename=clean_filename,
        media_type=media_type
    )


@app.get("/api/exports")
async def list_exports():
    """
    List all generated artifacts available for download.
    """
    exports = []
    if EXPORT_DIR.exists():
        for f in sorted(EXPORT_DIR.iterdir(), key=os.path.getmtime, reverse=True):
            if f.is_file() and (f.suffix in [".pptx", ".docx", ".pdf"]):
                exports.append({
                    "filename": f.name,
                    "type": "presentation" if f.suffix == ".pptx" else "document",
                    "size": f.stat().st_size,
                    "created_at": datetime.fromtimestamp(f.stat().st_mtime).isoformat(),
                    "download_url": f"/api/download/{f.name}"
                })
    return {"exports": exports}


# ============================================================
# API ROUTES: DEEP CODE GENERATION & REFACTORING
# ============================================================

@app.post("/api/code/generate")
async def generate_code_endpoint(req: CodeGenerateRequest):
    """
    Multi-file project scaffolding & deep code synthesis.
    Generates complete, production-grade files.
    """
    try:
        result = code_engine.generate_multi_file_scaffold(
            prompt=req.prompt,
            tech_stack=req.tech_stack,
            project_name=req.project_name,
            context=req.context
        )
        return result
    except Exception as exc:
        raise HTTPException(500, f"Code generation failed: {str(exc)}")


@app.post("/api/code/refactor")
async def refactor_code_endpoint(req: CodeRefactorRequest):
    """
    Deep automated refactoring with clean design patterns and type safety.
    """
    try:
        result = code_engine.deep_refactor_code(
            code_content=req.code,
            instructions=req.instructions,
            language=req.language
        )
        return result
    except Exception as exc:
        raise HTTPException(500, f"Code refactoring failed: {str(exc)}")


@app.post("/api/code/synthesize-tests")
async def synthesize_tests_endpoint(req: TestSynthesizeRequest):
    """
    Synthesize comprehensive unit, boundary, and edge-case test suites.
    """
    try:
        result = code_engine.synthesize_test_suite(
            source_code_or_spec=req.code,
            language=req.language,
            framework=req.framework,
            context=req.context
        )
        return result
    except Exception as exc:
        raise HTTPException(500, f"Test synthesis failed: {str(exc)}")


@app.post("/api/code/review")
async def review_code_endpoint(req: CodeReviewRequest):
    """
    Perform deep static code review, security audit, and quality scoring.
    """
    try:
        result = code_engine.perform_code_review(
            code_or_diff=req.code,
            language=req.language,
            context=req.context
        )
        return result
    except Exception as exc:
        raise HTTPException(500, f"Code review failed: {str(exc)}")


# ============================================================
# API ROUTES: AUTONOMOUS SOLVE PIPELINE & SSE STREAMING
# ============================================================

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
            outcome = agent.solve_issue(req.repo, req.issue_number, job_id=job_id)
            log_capture.flush()
            if isinstance(outcome, dict):
                job.result = outcome
                if outcome.get("success"):
                    job.status = "completed"
                    job.add_log(outcome.get("message", "Workflow completed successfully!"), "success")
                else:
                    job.status = "failed"
                    job.error = outcome.get("error") or outcome.get("message") or "Workflow did not complete"
                    job.add_log(f"Workflow failed: {job.error}", "error")
            else:
                job.status = "completed"
                job.result = {"message": f"Successfully processed issue #{req.issue_number}"}
                job.add_log("Workflow completed successfully!", "success")
        except Exception as exc:
            log_capture.flush()
            # A cancelled job reports a clean "cancelled" status rather than a failure.
            if job_id in cancelled_jobs:
                job.status = "cancelled"
                job.cancelled = True
                job.error = None
                job.add_log("🛑 Job cancelled by user.", "warning")
            else:
                job.status = "failed"
                job.error = str(exc)
                job.add_log(f"Error: {str(exc)}", "error")
                job.add_log(traceback.format_exc(), "error")
        finally:
            sys.stdout = old_stdout
            cancelled_jobs.discard(job_id)

    thread = threading.Thread(target=run_solve, daemon=True)
    thread.start()

    return {"job_id": job_id, "status": "started"}


@app.post("/api/solve/{job_id:path}/cancel")
async def cancel_solve(job_id: str):
    """
    Request that a running solve job stop.

    The agent checks for cancellation between pipeline stages, so a job
    aborts cleanly before any git side effects (branch/commit/push/PR).
    """
    if job_id not in active_jobs:
        raise HTTPException(404, "Job not found")

    job = active_jobs[job_id]
    if job.status not in ("running", "pending"):
        return {"status": "already_finished", "job_id": job_id}

    cancelled_jobs.add(job_id)
    agent.cancel_job(job_id)
    job.add_log("🛑 Cancellation requested by user. Finishing current step...", "warning")
    return {"status": "cancelling", "job_id": job_id}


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

    host = os.getenv("ISABELLE_HOST", "0.0.0.0")
    port = int(os.getenv("ISABELLE_PORT", "8787"))
    probe_host = "127.0.0.1"

    # Avoid a confusing Uvicorn startup/shutdown traceback when the user
    # launches a second copy while Isabelle is already serving this port.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.settimeout(0.5)
        port_in_use = probe.connect_ex((probe_host, port)) == 0

    if port_in_use:
        try:
            import urllib.request

            with urllib.request.urlopen(
                f"http://{probe_host}:{port}/api/health",
                timeout=2,
            ) as response:
                health = json.loads(response.read().decode("utf-8"))
            if health.get("agent") == "Isabelle":
                print(
                    f"Isabelle is already running at "
                    f"http://127.0.0.1:{port}. Using the existing server."
                )
            else:
                raise RuntimeError(
                    f"Port {port} is already occupied by another service. "
                    "Set ISABELLE_PORT to a free port and update the frontend API URL."
                )
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            raise RuntimeError(
                f"Port {port} is already occupied. "
                "Set ISABELLE_PORT to a free port before starting Isabelle."
            ) from exc
    else:
        uvicorn.run(app, host=host, port=port)
