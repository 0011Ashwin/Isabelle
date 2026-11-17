"""Model-call tracing for Isabelle.

The local JSONL record is the source of truth for debugging FreeLLMAPI calls.
LangSmith receives the same call as an LLM run when its SDK and credentials are
available, without making tracing a prerequisite for using the agent.
"""

from __future__ import annotations

import json
import os
import threading
import time
import uuid
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

try:
    from langsmith import Client as LangSmithClient
except ImportError:  # Optional until the dependency is installed.
    LangSmithClient = None


_recent_calls: deque[dict[str, Any]] = deque(maxlen=200)
_lock = threading.Lock()
_langsmith_client: Any = None
_langsmith_warning_logged = False


def _env(name: str, default: str = "") -> str:
    value = os.getenv(name, default).strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1].strip()
    return value


def _jsonable(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, dict):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    if hasattr(value, "model_dump"):
        return _jsonable(value.model_dump())
    if hasattr(value, "dict"):
        return _jsonable(value.dict())
    return str(value)


def _langsmith() -> Any:
    global _langsmith_client, _langsmith_warning_logged
    if _langsmith_client is not None:
        return _langsmith_client
    if LangSmithClient is None:
        if not _langsmith_warning_logged:
            print("⚠️ LangSmith SDK is not installed; local model traces remain enabled.")
            _langsmith_warning_logged = True
        return None
    if not (_env("LANGCHAIN_API_KEY") or _env("LANGSMITH_API_KEY")):
        return None
    try:
        _langsmith_client = LangSmithClient(
            api_url=_env("LANGCHAIN_ENDPOINT", "https://api.smith.langchain.com"),
            api_key=_env("LANGCHAIN_API_KEY") or _env("LANGSMITH_API_KEY"),
        )
    except Exception as exc:
        if not _langsmith_warning_logged:
            print(f"⚠️ LangSmith tracing is unavailable: {exc}")
            _langsmith_warning_logged = True
        return None
    return _langsmith_client


def _write_local(record: dict[str, Any]) -> None:
    path = Path(_env("LLM_TRACE_DIR", "obsidian_vault/LLM_Calls"))
    path.mkdir(parents=True, exist_ok=True)
    with (path / "model_calls.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")


def trace_model_call(
    request: Callable[[], Any],
    *,
    prompt: str,
    model: str,
    base_url: str,
    operation: str = "chat_completion",
) -> Any:
    """Execute and record one model call, including failures and full output."""
    call_id = str(uuid.uuid4())
    started = time.perf_counter()
    record: dict[str, Any] = {
        "id": call_id,
        "operation": operation,
        "model": model,
        "base_url": base_url,
        "project": _env("LANGSMITH_PROJECT", "Isabelle"),
        "started_at": datetime.now(timezone.utc).isoformat(),
        "request": {"messages": [{"role": "user", "content": prompt}]},
    }
    run_id = None
    client = _langsmith()
    if client is not None:
        try:
            run = client.create_run(
                name=operation,
                run_type="llm",
                inputs=record["request"],
                serialized={"name": model, "type": "freellmapi"},
                project_name=record["project"],
                extra={"metadata": {"source": "FreeLLMAPI", "call_id": call_id}},
            )
            run_id = str(getattr(run, "id", run.get("id") if isinstance(run, dict) else run))
        except Exception as exc:
            record["langsmith_error"] = str(exc)

    try:
        response = request()
        record["response"] = _jsonable(response)
        record["status"] = "success"
        record["latency_ms"] = round((time.perf_counter() - started) * 1000, 2)
        if client is not None and run_id:
            try:
                client.update_run(run_id, outputs={"response": record["response"]})
            except Exception as exc:
                record["langsmith_error"] = str(exc)
        return response
    except Exception as exc:
        record["status"] = "error"
        record["error"] = str(exc)
        record["latency_ms"] = round((time.perf_counter() - started) * 1000, 2)
        if client is not None and run_id:
            try:
                client.update_run(run_id, error=str(exc))
            except Exception as trace_exc:
                record["langsmith_error"] = str(trace_exc)
        raise
    finally:
        with _lock:
            _recent_calls.appendleft(record)
        try:
            _write_local(record)
        except OSError as exc:
            print(f"⚠️ Could not persist local model trace: {exc}")


def recent_calls(limit: int = 50) -> list[dict[str, Any]]:
    """Return recent calls for the dashboard without exposing API credentials."""
    with _lock:
        return list(_recent_calls)[: max(1, min(limit, 200))]
