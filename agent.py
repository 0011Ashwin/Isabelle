"""
Autonomous GitHub Coding Agent powered by FreeLLMAPI.

Workflow:

    GitHub Issue
        ↓
    Clone / locate repository
        ↓
    Read repository structure
        ↓
    FreeLLMAPI plans solution
        ↓
    Read relevant files
        ↓
    FreeLLMAPI generates implementation
        ↓
    Apply changes
        ↓
    Run tests
        ↓
    Repair automatically if tests fail
        ↓
    Create branch
        ↓
    Commit
        ↓
    Push
        ↓
    Create Pull Request

Environment variables:

    Free_LLM_API_KEY
    Free_LLM_BASE_URL
    ANTHROPIC_MODEL
    AUTO_PR
    MAX_REPAIR_ATTEMPTS
    MAX_FILE_SIZE

Example:

    set Free_LLM_BASE_URL=http://127.0.0.1:31415
    set Free_LLM_API_KEY=YOUR_FREELLMAPI_KEY
    set ANTHROPIC_MODEL=auto
    set AUTO_PR=true
    set MAX_REPAIR_ATTEMPTS=3

Run:

    python agent.py
"""

import json
import os
import re
import subprocess
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from openai import OpenAI
import openai
from tracing import recent_calls, trace_model_call


# ============================================================
# CONFIGURATION
# ============================================================

def env(
    name,
    default=None,
):
    """
    Read an environment variable and strip accidental
    whitespace / surrounding quotes.

    Trailing spaces in API keys become illegal HTTP header
    values (httpcore LocalProtocolError).
    """

    value = os.environ.get(
        name,
        default,
    )

    if value is None:
        return None

    cleaned = str(value).strip()

    if (
        len(cleaned) >= 2
        and cleaned[0] == cleaned[-1]
        and cleaned[0] in {'"', "'"}
    ):
        cleaned = cleaned[1:-1].strip()

    return cleaned


BASE_PROJECT_PATH = Path.cwd()

REPO_PATH = str(
    BASE_PROJECT_PATH
)

MODEL = env("Free_LLM_MODEL") or env("ANTHROPIC_MODEL", "auto")

# FreeLLMAPI is OpenAI-compatible. Keep the old ANTHROPIC_* names as
# fallbacks so existing configurations continue to work.
BASE_URL = env("Free_LLM_BASE_URL") or env(
    "ANTHROPIC_BASE_URL",
    "http://127.0.0.1:31415",
)
API_KEY = env("Free_LLM_API_KEY") or env(
    "ANTHROPIC_API_KEY",
    "freellmapi-local",
)


def normalize_base_url(base_url):
    """Return an OpenAI SDK base URL that targets the API namespace."""
    normalized = str(base_url).strip().rstrip("/")
    if not re.search(r"/v\d+$", normalized):
        normalized += "/v1"
    return normalized

AUTO_PR = (
    env(
        "AUTO_PR",
        "true",
    ).lower()
    == "true"
)

MAX_REPAIR_ATTEMPTS = int(
    env(
        "MAX_REPAIR_ATTEMPTS",
        "3",
    )
)

MAX_FILE_SIZE = int(
    env(
        "MAX_FILE_SIZE",
        "150000",
    )
)

OBSIDIAN_VAULT_PATH = env(
    "OBSIDIAN_VAULT_PATH",
    str(BASE_PROJECT_PATH / "obsidian_vault"),
)

OBSIDIAN_ENABLED = (
    env(
        "OBSIDIAN_ENABLED",
        "true",
    ).lower()
    == "true"
)

LLM_TRACE_ENABLED = (
    env("LLM_TRACE_ENABLED", "true").lower() == "true"
)

from obsidian import ObsidianBrain, brain

def get_llm_client(base_url=None, api_key=None):
    """
    Create an OpenAI-compatible client pointed at the local FreeLLMAPI server.

    FreeLLMAPI exposes an OpenAI-compatible /v1/chat/completions endpoint,
    so we use the OpenAI Python SDK with base_url/api_key overrides.
    """
    b_url = normalize_base_url(base_url or BASE_URL)
    a_key = api_key or API_KEY
    return OpenAI(
        base_url=b_url,
        api_key=a_key,
    )


# Default global client
client = get_llm_client()


# ============================================================
# JOB CANCELLATION
# ============================================================

# Populated by server.py when a user cancels a running solve job.
# The solve loop polls this set between stages so a cancelled job
# aborts cleanly instead of racing to create a Pull Request.
CANCELLED_JOBS = set()


def is_cancelled(job_id):
    """Return True if the given job has been requested to stop."""
    return job_id in CANCELLED_JOBS


def cancel_job(job_id):
    """Mark a job as cancelled. Safe to call for unknown job_ids."""
    CANCELLED_JOBS.add(job_id)


# ============================================================
# LLM HELPERS
# ============================================================

def extract_text(response):
    """
    Extract the visible assistant text from a FreeLLMAPI chat completion.

    FreeLLMAPI returns OpenAI-shaped responses (response.choices[0].message.content),
    but some routed models also emit reasoning blocks. We prefer the visible
    message content and fall back to reasoning text only if nothing else exists.
    """
    parts = []

    try:
        choices = getattr(response, "choices", None) or []
    except Exception:
        choices = []

    for choice in choices:
        msg = getattr(choice, "message", None)
        if msg is None:
            continue
        content = getattr(msg, "content", None)
        if content:
            parts.append(content)

    if not parts:
        # Some reasoning-only models put output in reasoning / reasoning_details
        for choice in choices:
            msg = getattr(choice, "message", None)
            if msg is None:
                continue
            reasoning = getattr(msg, "reasoning", None)
            if reasoning:
                parts.append(reasoning)

    return "\n".join(parts).strip()


def call_llm(
    prompt,
    max_tokens=4000,
    client_instance=None,
    model_name=None,
):
    """
    Send a request through the local FreeLLMAPI server.
    """
    active_client = client_instance or client
    active_model = model_name or MODEL

    try:

        request = lambda: active_client.chat.completions.create(
            model=active_model,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        response = (
            trace_model_call(
                request,
                prompt=prompt,
                model=active_model,
                base_url=BASE_URL,
            )
            if LLM_TRACE_ENABLED
            else request()
        )

    except Exception as exc:

        message = str(exc)

        if "Illegal header value" in message:
            raise RuntimeError(
                "FreeLLMAPI request failed: ANTHROPIC_API_KEY "
                "contains whitespace or quotes, which makes "
                "an illegal HTTP header.\n"
                "Reset it without trailing spaces, e.g.\n"
                "  set ANTHROPIC_API_KEY=your-key"
            ) from exc

        raise RuntimeError(
            f"FreeLLMAPI request failed:\n{exc}"
        ) from exc

    text = extract_text(
        response
    )

    if not text:

        raise RuntimeError(
            "FreeLLMAPI returned no visible text."
        )

    return text


def call_llm_with_retry(
    prompt,
    validator=None,
    max_tokens=4000,
    client_instance=None,
    model_name=None,
    model=None,
    base_url=None,
    api_key=None,
):
    """
    Call FreeLLMAPI and retry once when the response format is invalid.
    """
    active_model = model or model_name or MODEL
    if base_url or api_key:
        active_client = get_llm_client(base_url, api_key)
    else:
        active_client = client_instance or client

    if validator is None:
        return call_llm(
            prompt,
            max_tokens=max_tokens,
            client_instance=active_client,
            model_name=active_model,
        )

    last_response = ""

    for attempt in range(2):

        last_response = call_llm(
            prompt,
            max_tokens=max_tokens,
            client_instance=active_client,
            model_name=active_model,
        )

        if validator(last_response):
            return last_response

        if attempt == 0:
            print("\n⚠️ Model response did not match the expected format. Retrying...")
            prompt += """

IMPORTANT RETRY:
Your previous response was invalid.
Return ONLY the requested markers.
Follow the exact requested format.
"""

    raise RuntimeError(
        "FreeLLMAPI failed to return a valid response after 2 attempts.\n\n"
        "Last response:\n" + last_response
    )


# ============================================================
# PLAN PARSER
# ============================================================

def is_valid_plan_response(
    text,
):
    """
    Validate planning markers.
    """
    return (
        "<<<APPROACH_START>>>" in text
        and "<<<APPROACH_END>>>" in text
    )


def extract_plan(
    text,
    available_files=None,
):
    """
    Extract approach and existing repository files.
    """
    if not is_valid_plan_response(text):
        return text.strip()

    approach_match = re.search(
        r"<<<APPROACH_START>>>\s*"
        r"(.*?)"
        r"\s*<<<APPROACH_END>>>",
        text,
        re.DOTALL,
    )

    files_match = re.search(
        r"<<<FILES_START>>>\s*"
        r"(.*?)"
        r"\s*<<<FILES_END>>>",
        text,
        re.DOTALL,
    )

    if not approach_match:
        return text.strip()

    approach = approach_match.group(1).strip()

    files_to_read = []
    if available_files and files_match:
        available_map = {
            os.path.normpath(filepath).lower(): filepath
            for filepath in available_files
        }
        for line in files_match.group(1).splitlines():
            filepath = line.strip()
            if not filepath:
                continue
            normalized = os.path.normpath(filepath).lower()
            if normalized in available_map:
                files_to_read.append(available_map[normalized])
        files_to_read = list(dict.fromkeys(files_to_read))

    return {
        "approach": approach,
        "files_to_read": files_to_read,
    }


# ============================================================
# FILE CHANGE PARSER
# ============================================================

def is_valid_fix_response(
    text,
):
    """
    Validate implementation markers.
    """
    return (
        ("<<<FILE_START>>>" in text and "<<<FILE_END>>>" in text)
        or ("```filename:" in text or "```path:" in text or "```" in text)
    )


def extract_file_changes(
    text,
):
    """
    Extract generated files from <<<FILE_START>>> or ``` code blocks.
    """
    changes = []
    invalid_exact = {
        "file.py", "file.md", "file.txt", "example.py",
        "relative/path/to/file.ext", "path/to/file.py",
    }

    # Pattern 1: <<<FILE_START>>> PATH: filepath ... <<<FILE_END>>>
    pattern1 = re.compile(
        r"<<<FILE_START>>>\s*PATH:\s*(.*?)\s*\n(.*?)\s*<<<FILE_END>>>",
        re.DOTALL,
    )
    matches1 = pattern1.findall(text)
    for filepath, content in matches1:
        filepath = filepath.strip().replace("\\", "/")
        if filepath and filepath.lower() not in invalid_exact:
            changes.append({"path": filepath, "content": content.rstrip()})

    # Pattern 2: ```filename:path/to/file.ext or ```path/to/file.ext
    if not changes:
        pattern2 = re.compile(
            r"```(?:filename:|path:)?([a-zA-Z0-9_\-\./]+)\s*\n(.*?)\s*```",
            re.DOTALL,
        )
        matches2 = pattern2.findall(text)
        for filepath, content in matches2:
            filepath = filepath.strip().replace("\\", "/")
            if filepath and filepath.lower() not in invalid_exact and "." in filepath:
                changes.append({"path": filepath, "content": content.rstrip()})

    # Deduplicate
    deduplicated = {}
    for change in changes:
        clean_path = os.path.normpath(change["path"]).replace("\\", "/")
        deduplicated[clean_path] = change["content"]

    changes_list = [
        {"path": path, "content": content}
        for path, content in deduplicated.items()
    ]

    description_match = re.search(
        r"<<<PR_DESCRIPTION_START>>>\s*(.*?)\s*<<<PR_DESCRIPTION_END>>>",
        text,
        re.DOTALL,
    )
    pr_description = description_match.group(1).strip() if description_match else "Automated fix for the GitHub issue."

    # Return dict format if called as dict or return raw dict
    result_dict = {
        "changes": changes_list,
        "pr_description": pr_description,
    }
    return result_dict


# ============================================================
# GITHUB
# ============================================================

def get_github_user():
    """
    Get authenticated GitHub user details via GitHub CLI.
    """
    result = subprocess.run(
        ["gh", "api", "user"],
        capture_output=True,
        text=True,
        cwd=str(BASE_PROJECT_PATH)
    )
    if result.returncode != 0:
        return {"authenticated": False, "error": result.stderr}
    try:
        data = json.loads(result.stdout)
        return {
            "authenticated": True,
            "login": data.get("login"),
            "name": data.get("name") or data.get("login"),
            "avatar_url": data.get("avatar_url"),
            "html_url": data.get("html_url")
        }
    except Exception as exc:
        return {"authenticated": False, "error": str(exc)}


def get_user_repositories(limit=30):
    """
    List repositories accessible by authenticated GitHub user.
    """
    result = subprocess.run(
        ["gh", "repo", "list", "--limit", str(limit), "--json", "nameWithOwner,description,isPrivate,defaultBranchRef"],
        capture_output=True,
        text=True,
        cwd=str(BASE_PROJECT_PATH)
    )
    if result.returncode != 0:
        return []
    try:
        repos = json.loads(result.stdout)
        formatted = []
        for r in repos:
            formatted.append({
                "nameWithOwner": r.get("nameWithOwner"),
                "description": r.get("description", ""),
                "isPrivate": r.get("isPrivate", False),
                "defaultBranch": r.get("defaultBranchRef", {}).get("name", "main") if isinstance(r.get("defaultBranchRef"), dict) else "main"
            })
        return formatted
    except Exception:
        return []


def get_repo_issues(repo, limit=20):
    """
    Fetch open issues for a target repository.
    """
    result = subprocess.run(
        ["gh", "issue", "list", "--repo", repo, "--limit", str(limit), "--json", "number,title,state,author,labels,createdAt,body"],
        capture_output=True,
        text=True,
        cwd=str(BASE_PROJECT_PATH)
    )
    if result.returncode != 0:
        return []
    try:
        issues = json.loads(result.stdout)
        formatted = []
        for issue in issues:
            author_val = issue.get("author")
            author_name = author_val.get("login") if isinstance(author_val, dict) else str(author_val)
            formatted.append({
                "number": issue.get("number"),
                "title": issue.get("title"),
                "state": issue.get("state"),
                "author": author_name,
                "body": issue.get("body", ""),
                "labels": [l.get("name") if isinstance(l, dict) else str(l) for l in issue.get("labels", [])],
                "created_at": issue.get("createdAt")
            })
        return formatted
    except Exception:
        return []


def merge_pr(repo, pr_number, merge_method="merge", delete_branch=True, repo_dir=None):
    """
    Merge a pull request on GitHub via GitHub CLI.
    """
    cmd = ["gh", "pr", "merge", str(pr_number), "--repo", repo, f"--{merge_method}"]
    if delete_branch:
        cmd.append("--delete-branch")

    active_path = repo_dir or REPO_PATH
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        cwd=str(active_path)
    )

    if result.returncode != 0:
        raise RuntimeError(f"Failed to merge Pull Request #{pr_number}:\n{result.stderr}")

    return result.stdout.strip() or f"Successfully merged PR #{pr_number} into main branch."


def get_issue(
    repo,
    issue_number,
):
    """
    Fetch GitHub issue using GitHub CLI.
    """

    result = subprocess.run(
        [
            "gh",
            "issue",
            "view",
            str(issue_number),
            "--repo",
            repo,
            "--json",
            "title,body,labels,comments",
        ],
        capture_output=True,
        text=True,
        cwd=str(
            BASE_PROJECT_PATH
        ),
    )

    if result.returncode != 0:

        raise RuntimeError(
            "Failed to fetch GitHub issue:\n"
            + result.stderr
        )

    try:

        return json.loads(
            result.stdout
        )

    except json.JSONDecodeError as exc:

        raise RuntimeError(
            "GitHub returned invalid JSON:\n"
            + result.stdout
        ) from exc


# ============================================================
# REPOSITORY PREPARATION
# ============================================================

def prepare_repository(
    repo,
    base_branch="main",
):
    """
    Make REPO_PATH point to the actual GitHub repository.
    If current directory matches, use it, else clone into ./workspaces/<repo-name>.
    """
    global REPO_PATH

    if "/" not in repo:
        raise ValueError(
            "GitHub repo must use OWNER/REPO format.\n"
            f"Received: {repo}"
        )

    owner, repo_name = repo.split("/", 1)
    if not owner or not repo_name:
        raise ValueError("GitHub repo must use OWNER/REPO format.")

    workspace_root = BASE_PROJECT_PATH / "workspaces"
    workspace_root.mkdir(parents=True, exist_ok=True)
    target = workspace_root / repo_name

    if target.exists():
        git_check = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=str(target),
            capture_output=True,
            text=True,
        )
        if git_check.returncode != 0:
            raise RuntimeError(
                f"Workspace exists but is not a Git repository:\n{target}"
            )
        print(f"   Using existing workspace:\n   {target}")
    else:
        print(f"\n📥 Cloning {repo}...")
        clone = subprocess.run(
            ["gh", "repo", "clone", repo, str(target)],
            cwd=str(BASE_PROJECT_PATH),
            capture_output=True,
            text=True,
        )
        if clone.returncode != 0:
            raise RuntimeError("Failed to clone repository:\n" + clone.stderr)
        print("   Repository cloned successfully.")

    REPO_PATH = str(target.resolve())

    if base_branch:
        subprocess.run(
            f'git checkout "{base_branch}"',
            shell=True,
            capture_output=True,
            cwd=REPO_PATH
        )

    print(f"   Active repository:\n   {REPO_PATH}")
    return REPO_PATH


# ============================================================
# REPOSITORY STRUCTURE
# ============================================================

def get_repo_structure(repo_dir=None):
    """
    Return repository files as sorted list.
    """
    base_path = Path(repo_dir or REPO_PATH).resolve()
    files = []
    excluded_dirs = {
        ".git", ".venv", "venv", "node_modules", "__pycache__",
        ".pytest_cache", ".mypy_cache", ".ruff_cache", ".idea", ".vscode", ".firecrawl",
    }
    for root, dirs, filenames in os.walk(base_path):
        dirs[:] = [d for d in dirs if d not in excluded_dirs]
        for filename in filenames:
            filepath = os.path.relpath(os.path.join(root, filename), base_path)
            files.append(filepath.replace("\\", "/"))
    return sorted(files)


def get_repo_context(repo_dir=None):
    """Build a bounded, factual snapshot before any issue implementation."""
    base_path = Path(repo_dir or REPO_PATH).resolve()
    files = get_repo_structure(base_path)
    priority_names = {
        "README.md", "pyproject.toml", "requirements.txt", "package.json",
        "Dockerfile", "docker-compose.yml", "Makefile",
    }
    tree = "\n".join(files)
    if len(tree) > 16000:
        tree = tree[:16000] + f"\n... ({len(files)} files total; tree truncated)"
    context_parts = ["REPOSITORY FILE TREE:\n" + tree]
    for filepath in files:
        if Path(filepath).name in priority_names:
            content = read_file(filepath, repo_dir=str(base_path))
            if not content.startswith(("[Binary", "File not found:", "[File too large")):
                context_parts.append(f"\n--- {filepath} ---\n{content[:6000]}")
    return "\n".join(context_parts)[:40000]


# ============================================================
# SAFE PATH
# ============================================================

def is_safe_relative_path(filepath, repo_dir=None):
    """
    Prevent files from escaping repository root.
    """
    base_path = Path(repo_dir or REPO_PATH).resolve()
    path = Path(filepath)
    if path.is_absolute():
        return False
    try:
        resolved = (base_path / path).resolve()
        resolved.relative_to(base_path)
        return True
    except ValueError:
        return False


# ============================================================
# FILE OPERATIONS
# ============================================================

def read_file(filepath, repo_dir=None):
    """
    Read repository file safely.
    """
    base_path = Path(repo_dir or REPO_PATH).resolve()
    path = Path(filepath)
    if path.is_absolute():
        target_path = path
    else:
        if not is_safe_relative_path(filepath, repo_dir):
            return f"Unsafe file path: {filepath}"
        target_path = base_path / filepath

    try:
        content = target_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return f"File not found: {filepath}"
    except UnicodeDecodeError:
        return f"[Binary/non-UTF8 file skipped: {filepath}]"

    if len(content) > MAX_FILE_SIZE:
        return f"[File too large to include: {filepath}]"
    return content


def write_file(filepath, content, repo_dir=None):
    """
    Write repository file safely.
    """
    base_path = Path(repo_dir or REPO_PATH).resolve()
    path = Path(filepath)
    if path.is_absolute():
        target_path = path
    else:
        if not is_safe_relative_path(filepath, repo_dir):
            raise RuntimeError(f"Unsafe file path rejected: {filepath}")
        target_path = base_path / filepath

    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(content, encoding="utf-8")


# ============================================================
# COMMAND EXECUTION
# ============================================================

def run_command(command, repo_dir=None):
    """
    Run shell command inside active repository.
    """
    base_path = str(Path(repo_dir or REPO_PATH).resolve())
    result = subprocess.run(
        command,
        shell=True,
        capture_output=True,
        text=True,
        cwd=base_path,
        timeout=300,
    )
    return {
        "stdout": result.stdout,
        "stderr": result.stderr,
        "returncode": result.returncode,
    }


# ============================================================
# GIT
# ============================================================

def git_status(repo_dir=None):
    result = run_command("git status --short", repo_dir=repo_dir)
    return result["stdout"].strip()


def git_diff(repo_dir=None):
    result = run_command("git diff", repo_dir=repo_dir)
    return result["stdout"]


def git_diff_stat(repo_dir=None):
    result = run_command("git diff --stat", repo_dir=repo_dir)
    return result["stdout"]


def get_untracked_files(repo_dir=None):
    result = run_command("git ls-files --others --exclude-standard", repo_dir=repo_dir)
    return [
        line.strip()
        for line in result["stdout"].splitlines()
        if line.strip()
    ]


def show_changes(repo_dir=None):
    """
    Display tracked and untracked changes.
    """
    print("\n=== GIT STATUS ===")
    status = git_status(repo_dir=repo_dir)
    if status:
        print(status)
    else:
        print("No tracked Git changes.")

    stat = git_diff_stat(repo_dir=repo_dir)
    if stat:
        print("\n=== DIFF STAT ===")
        print(stat)

    untracked = get_untracked_files(repo_dir=repo_dir)
    if untracked:
        print("\n=== NEW FILES ===")
        for filepath in untracked:
            print(f"  + {filepath}")
    print("\n========================")


# ============================================================
# TEST DETECTION
# ============================================================

def detect_test_command(repo_dir=None):
    """
    Detect repository test command.
    """
    files = get_repo_structure(repo_dir=repo_dir)
    normalized = {f.replace("\\", "/") for f in files}

    if "test_free_llmapi.py" in normalized:
        return "python test_free_llmapi.py"

    if "test_omniroute.py" in normalized:
        return "python test_omniroute.py"

    test_files = [
        f for f in normalized
        if (Path(f).name.startswith("test_") and f.endswith(".py"))
    ]

    if test_files:
        return "python -m pytest " + " ".join(f'"{f}"' for f in test_files)

    base = repo_dir or REPO_PATH
    if (
        Path(base, "pytest.ini").exists()
        or Path(base, "setup.cfg").exists()
    ):
        return "python -m pytest"

    pyproject = Path(base, "pyproject.toml")
    if pyproject.exists():
        content = read_file("pyproject.toml", repo_dir=base)
        if "[tool.pytest" in content:
            return "python -m pytest"

    package_json = Path(base, "package.json")
    if package_json.exists():
        try:
            package = json.loads(package_json.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            package = {}

        scripts = package.get("scripts", {})
        if "test" in scripts:
            test_script = str(scripts["test"]).lower()
            if "vitest" in test_script and " run" not in test_script:
                return "npm test -- --run"
            return "npm test"

        dependencies = {
            **package.get("dependencies", {}),
            **package.get("devDependencies", {}),
        }
        if "vitest" in dependencies:
            return "npx vitest run"
        if "jest" in dependencies:
            return "npx jest"

    return None


# ============================================================
# TESTS
# ============================================================

class TestResult(dict):
    def __iter__(self):
        yield self.get("passed", False)
        yield self.get("output", "")


def run_tests(repo_dir=None):
    """
    Run detected repository tests.
    """
    active_path = repo_dir or REPO_PATH
    print("\n🧪 Running tests...")
    command = detect_test_command(repo_dir=active_path)

    if not command:
        print("⚠️ No recognized test command found.")
        return TestResult({
            "passed": True,
            "skipped": True,
            "output": "No recognized test command.",
        })

    print(f"   Command: {command}")

    package_json = Path(active_path, "package.json")
    if package_json.exists() and command.startswith(("npm ", "npx ")):
        node_modules = Path(active_path, "node_modules")
        if not node_modules.exists():
            print("   Dependencies missing. Installing npm dependencies...")
            install = run_command(
                "npm install --no-audit --no-fund",
                repo_dir=active_path,
            )
            if install["returncode"] != 0:
                print((install["stdout"] + "\n" + install["stderr"]).strip())
                return TestResult({
                    "passed": False,
                    "skipped": False,
                    "output": "npm dependency installation failed:\n"
                              + (install["stdout"] + "\n" + install["stderr"]).strip(),
                })

    result = run_command(command, repo_dir=active_path)
    output = (result["stdout"] + "\n" + result["stderr"]).strip()
    if output:
        print(output)

    if result["returncode"] == 0:
        print("\n✅ Tests passed.")
        return TestResult({
            "passed": True,
            "skipped": False,
            "output": output,
        })

    print(f"\n❌ Tests failed (exit code {result['returncode']}).")
    return TestResult({
        "passed": False,
        "skipped": False,
        "output": output,
    })


# ============================================================
# APPLY CHANGES
# ============================================================

def apply_changes(
    changes,
):
    """
    Apply generated files.
    """

    print(
        "\nApplying changes..."
    )

    for change in changes:

        filepath = change[
            "path"
        ]

        content = change[
            "content"
        ]

        if not is_safe_relative_path(
            filepath
        ):

            raise RuntimeError(
                f"Unsafe path: {filepath}"
            )

        write_file(
            filepath,
            content,
        )

        print(
            f"   Updated: {filepath}"
        )


# ============================================================
# REPAIR
# ============================================================

def repair_from_test_failure(
    issue,
    test_output,
    changes,
    attempt,
):
    """
    Ask FreeLLMAPI to repair a failed implementation.
    """

    print(
        f"\n🔧 Automatic repair "
        f"{attempt}/{MAX_REPAIR_ATTEMPTS}"
    )

    current_files = []

    for change in changes:

        filepath = change[
            "path"
        ]

        content = read_file(
            filepath
        )

        current_files.append(
            f"--- {filepath} ---\n"
            f"{content}"
        )

    files_context = "\n\n".join(
        current_files
    )

    prompt = f"""
You are an expert software engineer repairing a GitHub issue.

ISSUE TITLE:
{issue['title']}

ISSUE BODY:
{issue.get('body') or ''}

TEST FAILURE:
{test_output}

CURRENT MODIFIED FILES:

{files_context}

Fix the test failure while preserving the issue requirements.

Rules:

- Return complete file contents.
- Do not return partial files.
- Do not use JSON.
- Do not use Markdown code fences.
- Do not use placeholder paths.
- Do not output thinking.
- Do not output safety commentary.

Return ONLY:

<<<FILE_START>>>
PATH: real/path/to/file.ext
<complete content>
<<<FILE_END>>>

Then:

<<<PR_DESCRIPTION_START>>>
Explain the repair.
<<<PR_DESCRIPTION_END>>>
"""

    response = call_llm_with_retry(
        prompt,
        validator=is_valid_fix_response,
        max_tokens=10000,
    )

    return extract_file_changes(
        response
    )


# ============================================================
# BRANCH
# ============================================================

def create_branch(
    branch_name,
    repo_dir=None,
):
    """
    Create a clean feature branch.
    """
    global REPO_PATH
    if repo_dir:
        REPO_PATH = str(repo_dir)

    print(
        f"\n🌿 Creating branch: {branch_name}"
    )

    # Make absolutely sure we are inside Git.
    check = run_command(
        "git rev-parse --show-toplevel"
    )

    if check["returncode"] != 0:

        raise RuntimeError(
            "Active REPO_PATH is not a Git repository:\n"
            f"{REPO_PATH}"
        )

    # Check if branch exists.
    existing = run_command(
        f'git branch --list "{branch_name}"'
    )

    if existing["stdout"].strip():

        print(
            "   Branch already exists locally."
        )

        current = run_command(
            "git branch --show-current"
        )

        if (
            current["stdout"].strip()
            == branch_name
        ):

            print(
                "   Already on requested branch."
            )

        else:

            delete = run_command(
                f'git branch -D "{branch_name}"'
            )

            if delete["returncode"] != 0:

                raise RuntimeError(
                    "Could not remove existing branch:\n"
                    + delete["stderr"]
                )

            create = run_command(
                f'git checkout -b "{branch_name}"'
            )

            if create["returncode"] != 0:

                raise RuntimeError(
                    "Failed to create branch:\n"
                    + create["stderr"]
                )

    else:

        create = run_command(
            f'git checkout -b "{branch_name}"'
        )

        if create["returncode"] != 0:

            raise RuntimeError(
                "Failed to create branch:\n"
                + create["stderr"]
            )

    print(
        "   Branch ready."
    )


# ============================================================
# COMMIT
# ============================================================

def commit_changes(
    title,
    repo_dir=None,
):
    """
    Stage all changes and commit.
    """
    global REPO_PATH
    if repo_dir:
        REPO_PATH = str(repo_dir)

    print(
        "\n📝 Committing changes..."
    )

    add = run_command(
        "git add -A"
    )

    if add["returncode"] != 0:

        raise RuntimeError(
            "git add failed:\n"
            + add["stderr"]
        )

    status = git_status()

    if not status:

        raise RuntimeError(
            "No Git changes detected. "
            "Nothing to commit."
        )

    safe_title = (
        title
        .replace(
            '"',
            '\\"',
        )
        .replace(
            "\n",
            " ",
        )
    )

    commit = run_command(
        f'git commit -m "fix: {safe_title}"'
    )

    if commit["returncode"] != 0:

        raise RuntimeError(
            "git commit failed:\n"
            + commit["stderr"]
        )

    print(
        "   Commit created."
    )


# ============================================================
# PUSH
# ============================================================

def push_branch(
    branch_name,
    repo_dir=None,
):
    """
    Push feature branch.
    """
    global REPO_PATH
    if repo_dir:
        REPO_PATH = str(repo_dir)

    print(
        f"\n🚀 Pushing branch: {branch_name}"
    )

    fetch = run_command(
        f'git fetch origin "{branch_name}"'
    )

    if (
        fetch["returncode"] != 0
        and "couldn't find remote ref" not in fetch["stderr"].lower()
    ):
        raise RuntimeError(
            "git fetch failed before push:\n"
            + fetch["stderr"]
        )

    remote_branch = run_command(
        f'git rev-parse --verify "refs/remotes/origin/{branch_name}"'
    )

    if remote_branch["returncode"] == 0:
        integrate = run_command(
            f'git rebase "origin/{branch_name}"'
        )

        if integrate["returncode"] != 0:
            run_command("git rebase --abort")
            raise RuntimeError(
                "git push blocked because the remote branch contains commits "
                "that could not be rebased automatically:\n"
                + integrate["stderr"]
            )

    result = run_command(
        f'git push -u origin "{branch_name}"'
    )

    if result["returncode"] != 0:

        raise RuntimeError(
            "git push failed:\n"
            + result["stderr"]
        )

    if result["stdout"]:
        print(
            result["stdout"]
        )

    if result["stderr"]:
        print(
            result["stderr"]
        )

    print(
        "   Branch pushed successfully."
    )


# ============================================================
# CREATE PR
# ============================================================

def create_pr(
    repo,
    issue_number,
    branch_name,
    title,
    body,
    repo_dir=None,
):
    """
    Create GitHub Pull Request.
    """

    print(
        "\n🔀 Creating Pull Request..."
    )

    cwd = str(repo_dir) if repo_dir else REPO_PATH

    result = subprocess.run(
        [
            "gh",
            "pr",
            "create",
            "--repo",
            repo,
            "--title",
            title,
            "--body",
            body,
            "--head",
            branch_name,
        ],
        capture_output=True,
        text=True,
        cwd=cwd,
    )

    if result.returncode != 0:

        raise RuntimeError(
            "Failed to create Pull Request:\n"
            + result.stderr
        )

    return result.stdout.strip()


# ============================================================
# MAIN WORKFLOW
# ============================================================

def solve_issue(
    repo,
    issue_number,
    job_id=None,
):
    """
    Complete GitHub Issue → PR workflow.

    If `job_id` is provided the pipeline checks for cancellation between
    stages so a user-requested stop aborts cleanly before any side effects
    (branch creation, commit, push, or PR creation).
    """

    def _check_cancel(stage_name):
        """Raise a clean cancellation error if the job was cancelled."""
        if job_id and is_cancelled(job_id):
            raise RuntimeError(
                f"Job cancelled by user during stage: {stage_name}"
            )

    # --------------------------------------------------------
    # 1. FETCH ISSUE
    # --------------------------------------------------------

    _check_cancel("fetch issue")

    print(
        f"\n1. Fetching issue #{issue_number}..."
    )

    issue = get_issue(
        repo,
        issue_number,
    )

    print(
        f"   Title: {issue['title']}"
    )

    issue_body = (
        issue.get(
            "body"
        )
        or "(No issue body provided.)"
    )

    # Log run start to Obsidian Second Brain
    brain.log_run_start(repo, issue_number, issue["title"], issue_body)

    # --------------------------------------------------------
    # 2. PREPARE REPOSITORY
    # --------------------------------------------------------

    _check_cancel("prepare repository")

    print(
        "\n2. Preparing local Git repository..."
    )

    prepare_repository(
        repo
    )

    # --------------------------------------------------------
    # 3. READ STRUCTURE
    # --------------------------------------------------------

    print(
        "\n3. Reading repository structure..."
    )

    available_files = (
        get_repo_structure()
    )

    structure = "\n".join(
        available_files
    )
    repo_context = get_repo_context()

    print(
        f"   Found {len(available_files)} files."
    )

    if not available_files:

        raise RuntimeError(
            "No repository files found."
        )

    print("\n   Building repository understanding context before issue analysis...")
    understanding_prompt = f"""
You are Isabelle's repository-understanding specialist. Do not propose edits yet.
Study the factual repository snapshot below and summarize its architecture,
entry points, test commands, conventions, and likely risk areas.
Never invent files or behavior. Mark unknowns as unknown.

{repo_context}
"""
    repo_understanding = call_llm_with_retry(
        understanding_prompt,
        max_tokens=3500,
    )

    # --------------------------------------------------------
    # 4. PLAN
    # --------------------------------------------------------

    _check_cancel("plan solution")

    print(
        "\n4. Analyzing issue with FreeLLMAPI..."
    )

    analysis_prompt = f"""
You are an expert software engineer analyzing a GitHub issue.

ISSUE TITLE:
{issue['title']}

ISSUE BODY:
{issue_body}

ACTUAL REPOSITORY FILES:
{structure}

REPOSITORY UNDERSTANDING:
{repo_understanding}

Tasks:

1. Understand the issue.
2. Identify the likely root cause.
3. Select EXISTING files that need inspection.
4. Explain the proposed solution.

Rules:

- Only select paths from ACTUAL REPOSITORY FILES.
- Never invent paths.
- Never use placeholders.
- Do not list README.md if it does not exist.
- New files are created during implementation.
- Do not return JSON.
- Do not use Markdown fences.
- Do not output thinking.
- Do not output safety commentary.

Return ONLY:

<<<APPROACH_START>>>
Actual 2-4 sentence approach.
<<<APPROACH_END>>>

<<<FILES_START>>>
Existing repository file paths only.
One per line.
<<<FILES_END>>>
"""

    plan_text = call_llm_with_retry(
        analysis_prompt,
        validator=is_valid_plan_response,
        max_tokens=3000,
    )

    print(
        "\n=== RAW PLANNING RESPONSE ==="
    )

    print(
        plan_text
    )

    print(
        "=============================="
    )

    plan = extract_plan(
        plan_text,
        available_files,
    )

    approach = plan[
        "approach"
    ]

    files_to_read = plan[
        "files_to_read"
    ]

    print(
        f"\n   Approach: {approach}"
    )

    print(
        f"   Files: {files_to_read}"
    )

    # Log Planner step to Obsidian Second Brain
    brain.log_planner_step(repo, issue_number, approach, files_to_read, MODEL)

    # --------------------------------------------------------
    # 5. READ FILES
    # --------------------------------------------------------

    print(
        "\n5. Reading relevant files..."
    )

    file_contents = {}

    for filepath in files_to_read:

        content = read_file(
            filepath
        )

        if (
            content.startswith(
                "[Binary"
            )
            or content.startswith(
                "File not found:"
            )
            or content.startswith(
                "[File too large"
            )
        ):

            print(
                f"   Skipping: {filepath}"
            )

            continue

        file_contents[
            filepath
        ] = content

        print(
            f"   Read: {filepath}"
        )

    if file_contents:

        files_context = "\n\n".join(
            [
                f"--- {path} ---\n{content}"
                for path, content
                in file_contents.items()
            ]
        )

    else:

        files_context = (
            "[No existing files selected.]"
        )

        print(
            "   No existing files selected."
        )

    # --------------------------------------------------------
    # 6. GENERATE FIX
    # --------------------------------------------------------

    _check_cancel("generate fix")

    print(
        "\n6. Generating code/documentation "
        "with FreeLLMAPI..."
    )

    fix_prompt = f"""
You are an expert software engineer implementing a GitHub issue.

ISSUE TITLE:
{issue['title']}

ISSUE BODY:
{issue_body}

PROPOSED APPROACH:
{approach}

ACTUAL REPOSITORY FILES:
{structure}

RELEVANT FILE CONTENT:

{files_context}

Tasks:

1. Implement the issue.
2. Write code where needed.
3. Write documentation where needed.
4. If documentation requires a README and it does not exist,
   create README.md.
5. Preserve existing behavior.
6. Make the smallest sensible changes.
7. Return COMPLETE contents of every modified/created file.
8. Never return partial files.
9. Do not return JSON.
10. Do not use Markdown code fences.
11. Do not output thinking.
12. Do not output safety commentary.
13. Never use placeholder paths.

Return ONLY:

<<<FILE_START>>>
PATH: actual/relative/path.ext
<complete file contents>
<<<FILE_END>>>

Repeat for every changed file.

Then:

<<<PR_DESCRIPTION_START>>>
Describe the implementation.
<<<PR_DESCRIPTION_END>>>
"""

    fix_text = call_llm_with_retry(
        fix_prompt,
        validator=is_valid_fix_response,
        max_tokens=12000,
    )

    print(
        "\n=== MODEL FIX RESPONSE ==="
    )

    print(
        fix_text
    )

    print(
        "=========================="
    )

    fix = extract_file_changes(
        fix_text
    )

    changes = fix[
        "changes"
    ]

    pr_description = fix[
        "pr_description"
    ]

    # Log Coder step to Obsidian Second Brain
    brain.log_coder_step(repo, issue_number, changes, pr_description, MODEL, attempt=0)

    # --------------------------------------------------------
    # 7. APPLY
    # --------------------------------------------------------

    _check_cancel("apply changes")

    print(
        "\n7. Applying changes..."
    )

    apply_changes(
        changes
    )

    # --------------------------------------------------------
    # 8. REVIEW
    # --------------------------------------------------------

    print(
        "\n8. Reviewing generated changes..."
    )

    show_changes()

    # --------------------------------------------------------
    # 9. TEST / REPAIR LOOP
    # --------------------------------------------------------

    print(
        "\n9. Starting test/repair loop..."
    )

    final_test = None

    for attempt in range(
        MAX_REPAIR_ATTEMPTS + 1
    ):

        _check_cancel("test/repair loop")

        final_test = run_tests()

        # Log Tester step to Obsidian Second Brain
        brain.log_tester_step(repo, issue_number, final_test, attempt=attempt)

        if final_test[
            "passed"
        ]:

            break

        if (
            attempt
            >= MAX_REPAIR_ATTEMPTS
        ):

            print(
                "\n❌ Maximum repair attempts reached."
            )

            print(
                "PR creation cancelled."
            )

            brain.log_reviewer_step(repo, issue_number, "", "", success=False)
            return {
                "success": False,
                "stage": "test",
                "error": "Maximum repair attempts reached; Pull Request creation cancelled.",
            }

        repaired = (
            repair_from_test_failure(
                issue,
                final_test[
                    "output"
                ],
                changes,
                attempt + 1,
            )
        )
        if not isinstance(repaired, dict):
            return {
                "success": False,
                "stage": "test",
                "error": "The repair model did not return usable file changes.",
            }

        repaired_changes = repaired.get("changes")
        if not isinstance(repaired_changes, list) or not repaired_changes:
            return {
                "success": False,
                "stage": "test",
                "error": "The repair model did not produce any file changes.",
            }

        changes = repaired_changes
        pr_description = repaired.get("pr_description") or "Automated repair for the test failure."

        # Log Repair Coder step to Obsidian Second Brain
        brain.log_coder_step(repo, issue_number, changes, pr_description, MODEL, attempt=attempt + 1)

        apply_changes(
            changes
        )

    if not final_test[
        "passed"
    ]:

        print(
            "\n❌ Tests failed."
        )

        brain.log_reviewer_step(repo, issue_number, "", "", success=False)
        return {
            "success": False,
            "stage": "test",
            "error": "Detected tests did not pass.",
        }

    # --------------------------------------------------------
    # 10. FINAL REVIEW
    # --------------------------------------------------------

    _check_cancel("final review")

    print(
        "\n10. Final changes:"
    )

    show_changes()

    # --------------------------------------------------------
    # 11. DRY RUN
    # --------------------------------------------------------

    if not AUTO_PR:

        print(
            "\n========================================"
        )

        print(
            "AUTO_PR=false"
        )

        print(
            "Stopping before branch push / PR."
        )

        print(
            f"Repository:"
            f"\n{REPO_PATH}"
        )

        print(
            "========================================"
        )

        brain.log_reviewer_step(repo, issue_number, "dry-run", "AUTO_PR=false", success=True)
        return {
            "success": True,
            "stage": "dry-run",
            "message": "Tests passed. AUTO_PR=false; changes were not pushed.",
        }

    # --------------------------------------------------------
    # 12. AUTONOMOUS PR
    # --------------------------------------------------------

    _check_cancel("autonomous PR")

    print(
        "\n========================================"
    )

    print(
        "🤖 AUTONOMOUS MODE ENABLED"
    )

    print(
        "Tests passed."
    )

    print(
        "Creating Pull Request..."
    )

    print(
        "========================================"
    )

    branch_name = (
        f"fix/issue-{issue_number}"
    )

    create_branch(
        branch_name
    )

    commit_changes(
        issue["title"]
    )

    push_branch(
        branch_name
    )

    pr_title = (
        f"Fix #{issue_number}: "
        f"{issue['title']}"
    )

    pr_body = f"""
## Summary

Fixes #{issue_number}

{pr_description}

## Testing

The autonomous coding agent ran:

    {detect_test_command() or "No test command detected"}

All detected tests passed.

## Generated By

Autonomous GitHub Coding Agent
using FreeLLMAPI / {MODEL}

Closes #{issue_number}
"""

    pr_url = create_pr(
        repo,
        issue_number,
        branch_name,
        pr_title,
        pr_body,
    )

    # Log Reviewer Step completion in Obsidian Second Brain
    brain.log_reviewer_step(repo, issue_number, branch_name, pr_url, success=True)

    print(
        "\n========================================"
    )

    print(
        "🎉 AUTONOMOUS WORKFLOW COMPLETE"
    )

    print(
        f"Issue: #{issue_number}"
    )

    print(
        f"Branch: {branch_name}"
    )

    print(
        f"Pull Request: {pr_url}"
    )

    print(
        "========================================"
    )
    return {
        "success": True,
        "stage": "pull-request",
        "message": "Autonomous workflow completed and Pull Request was created.",
        "pull_request_url": pr_url,
        "branch": branch_name,
    }


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    print(
        "========================================"
    )

    print(
        " Autonomous GitHub Coding Agent"
    )

    print(
        " Powered by FreeLLMAPI"
    )

    print(
        f" Model: {MODEL}"
    )

    print(
        f" Endpoint: {BASE_URL}"
    )

    print(
        f" Auto PR: {AUTO_PR}"
    )

    print(
        f" Max repair attempts: "
        f"{MAX_REPAIR_ATTEMPTS}"
    )

    print(
        "========================================"
    )

    repo = input(
        "\nGitHub repo "
        "(e.g. 0011Ashwin/test-repo): "
    ).strip()

    issue_number = input(
        "Issue number to fix: "
    ).strip()

    if not issue_number.isdigit():

        raise ValueError(
            "Issue number must be numeric."
        )

    solve_issue(
        repo,
        int(issue_number),
    )