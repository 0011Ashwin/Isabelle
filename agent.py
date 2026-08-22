"""
Autonomous GitHub Coding Agent powered by OmniRoute.

Workflow:

    GitHub Issue
        ↓
    Clone / locate repository
        ↓
    Read repository structure
        ↓
    OmniRoute plans solution
        ↓
    Read relevant files
        ↓
    OmniRoute generates implementation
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

    ANTHROPIC_API_KEY
    ANTHROPIC_BASE_URL
    ANTHROPIC_MODEL
    AUTO_PR
    MAX_REPAIR_ATTEMPTS
    MAX_FILE_SIZE

Example:

    set ANTHROPIC_BASE_URL=http://localhost:20128
    set ANTHROPIC_API_KEY=YOUR_OMNIROUTE_KEY
    set ANTHROPIC_MODEL=auto/best-free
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

from anthropic import Anthropic


# ============================================================
# CONFIGURATION
# ============================================================

BASE_PROJECT_PATH = Path.cwd()

REPO_PATH = str(
    BASE_PROJECT_PATH
)

MODEL = os.environ.get(
    "ANTHROPIC_MODEL",
    "auto/best-free",
)

BASE_URL = os.environ.get(
    "ANTHROPIC_BASE_URL",
    "http://localhost:20128",
)

API_KEY = os.environ.get(
    "ANTHROPIC_API_KEY"
)

AUTO_PR = (
    os.environ.get(
        "AUTO_PR",
        "true",
    ).lower()
    == "true"
)

MAX_REPAIR_ATTEMPTS = int(
    os.environ.get(
        "MAX_REPAIR_ATTEMPTS",
        "3",
    )
)

MAX_FILE_SIZE = int(
    os.environ.get(
        "MAX_FILE_SIZE",
        "150000",
    )
)


if not API_KEY:
    raise RuntimeError(
        "ANTHROPIC_API_KEY is not set.\n"
        "Set it to your OmniRoute API key."
    )


# ============================================================
# OMNIROUTE CLIENT
# ============================================================

client = Anthropic(
    base_url=BASE_URL,
    api_key=API_KEY,
)


# ============================================================
# LLM HELPERS
# ============================================================

def extract_text(response):
    """
    Extract visible text blocks.

    OmniRoute/free models may return ThinkingBlock objects,
    so response.content[0].text cannot be assumed.
    """

    parts = []

    for block in response.content:

        if getattr(
            block,
            "type",
            None,
        ) == "text":

            text = getattr(
                block,
                "text",
                "",
            )

            if text:
                parts.append(text)

    return "\n".join(
        parts
    ).strip()


def call_llm(
    prompt,
    max_tokens=4000,
):
    """
    Send a request through OmniRoute.
    """

    try:

        response = client.messages.create(
            model=MODEL,
            max_tokens=max_tokens,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        )

    except Exception as exc:

        raise RuntimeError(
            f"OmniRoute request failed:\n{exc}"
        ) from exc

    text = extract_text(
        response
    )

    if not text:

        raise RuntimeError(
            "OmniRoute returned no visible text."
        )

    return text


def call_llm_with_retry(
    prompt,
    validator,
    max_tokens=4000,
):
    """
    Call OmniRoute and retry once when the response format is invalid.
    """

    last_response = ""

    for attempt in range(2):

        last_response = call_llm(
            prompt,
            max_tokens=max_tokens,
        )

        if validator(
            last_response
        ):
            return last_response

        if attempt == 0:

            print(
                "\n⚠️ Model response did not match "
                "the expected format."
            )

            print(
                "Retrying with stricter instructions..."
            )

            prompt += """

IMPORTANT RETRY:

Your previous response was invalid.

Return ONLY the requested markers.

DO NOT:
- output thinking
- output User Safety
- output safety commentary
- output JSON
- output Markdown code fences
- output placeholder paths
- explain the instructions
- repeat the instructions

Follow the exact requested format.
"""

    raise RuntimeError(
        "OmniRoute failed to return a valid response "
        "after 2 attempts.\n\n"
        "Last response:\n"
        + last_response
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
        and "<<<FILES_START>>>" in text
        and "<<<FILES_END>>>" in text
    )


def extract_plan(
    text,
    available_files,
):
    """
    Extract approach and existing repository files.
    """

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
        raise ValueError(
            "Could not find APPROACH markers.\n\n"
            + text
        )

    if not files_match:
        raise ValueError(
            "Could not find FILES markers.\n\n"
            + text
        )

    approach = (
        approach_match
        .group(1)
        .strip()
    )

    available_map = {
        os.path.normpath(
            filepath
        ).lower(): filepath
        for filepath in available_files
    }

    files_to_read = []

    for line in files_match.group(1).splitlines():

        filepath = line.strip()

        if not filepath:
            continue

        normalized = os.path.normpath(
            filepath
        ).lower()

        # Reject LLM placeholders.
        if (
            normalized.startswith(
                "path/to/"
            )
            or normalized.startswith(
                "relative/path/to/"
            )
            or normalized.startswith(
                "example."
            )
            or normalized in {
                "file.py",
                "file.md",
                "file.txt",
                "relative/path/to/file.ext",
                "path/to/file1.py",
                "path/to/file2.py",
            }
        ):
            continue

        if normalized in available_map:

            files_to_read.append(
                available_map[
                    normalized
                ]
            )

    files_to_read = list(
        dict.fromkeys(
            files_to_read
        )
    )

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
        "<<<FILE_START>>>" in text
        and "<<<FILE_END>>>" in text
        and "<<<PR_DESCRIPTION_START>>>" in text
        and "<<<PR_DESCRIPTION_END>>>" in text
    )


def extract_file_changes(
    text,
):
    """
    Extract generated files.

    Expected:

    <<<FILE_START>>>
    PATH: README.md
    complete content
    <<<FILE_END>>>
    """

    pattern = re.compile(
        r"<<<FILE_START>>>\s*"
        r"PATH:\s*(.*?)\s*\n"
        r"(.*?)"
        r"\s*<<<FILE_END>>>",
        re.DOTALL,
    )

    matches = pattern.findall(
        text
    )

    if not matches:

        raise ValueError(
            "No valid file changes found.\n\n"
            "Raw response:\n"
            + text
        )

    changes = []

    invalid_exact = {
        "file.py",
        "file.md",
        "file.txt",
        "example.py",
        "relative/path/to/file.ext",
        "path/to/file.py",
        "path/to/file.md",
        "path/to/file.txt",
    }

    for filepath, content in matches:

        filepath = filepath.strip()

        normalized = (
            filepath
            .replace(
                "\\",
                "/",
            )
            .lower()
        )

        if not filepath:
            continue

        if (
            normalized in invalid_exact
            or normalized.startswith(
                "path/to/"
            )
            or normalized.startswith(
                "relative/path/to/"
            )
        ):

            print(
                f"   ⚠️ Ignoring placeholder: "
                f"{filepath}"
            )

            continue

        changes.append(
            {
                "path": filepath,
                "content": content.rstrip(),
            }
        )

    # Deduplicate paths.
    deduplicated = {}

    for change in changes:

        clean_path = os.path.normpath(
            change["path"]
        )

        deduplicated[
            clean_path
        ] = change["content"]

    changes = [
        {
            "path": path,
            "content": content,
        }
        for path, content
        in deduplicated.items()
    ]

    if not changes:

        raise ValueError(
            "Model returned only invalid/placeholder paths."
        )

    description_match = re.search(
        r"<<<PR_DESCRIPTION_START>>>\s*"
        r"(.*?)"
        r"\s*<<<PR_DESCRIPTION_END>>>",
        text,
        re.DOTALL,
    )

    if description_match:

        pr_description = (
            description_match
            .group(1)
            .strip()
        )

    else:

        pr_description = (
            "Automated fix for the GitHub issue."
        )

    return {
        "changes": changes,
        "pr_description": pr_description,
    }


# ============================================================
# GITHUB
# ============================================================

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
):
    """
    Make REPO_PATH point to the actual GitHub repository.

    If the current directory is already the requested repository,
    use it.

    Otherwise clone the requested repository into:

        ./workspaces/<repo-name>
    """

    global REPO_PATH

    current = Path(
        REPO_PATH
    ).resolve()

    # --------------------------------------------------------
    # Check whether current directory is a Git repository.
    # --------------------------------------------------------

    result = subprocess.run(
        [
            "git",
            "rev-parse",
            "--show-toplevel",
        ],
        cwd=str(current),
        capture_output=True,
        text=True,
    )

    if result.returncode == 0:

        repo_root = Path(
            result.stdout.strip()
        ).resolve()

        remote = subprocess.run(
            [
                "git",
                "remote",
                "get-url",
                "origin",
            ],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
        )

        if remote.returncode == 0:

            remote_url = (
                remote.stdout
                .strip()
                .lower()
            )

            expected = (
                f"github.com/{repo}"
                .lower()
            )

            if expected in remote_url:

                REPO_PATH = str(
                    repo_root
                )

                print(
                    f"   Using existing repository:"
                    f"\n   {REPO_PATH}"
                )

                return

    # --------------------------------------------------------
    # Validate repo format.
    # --------------------------------------------------------

    if "/" not in repo:

        raise ValueError(
            "GitHub repo must use OWNER/REPO format.\n"
            f"Received: {repo}"
        )

    owner, repo_name = repo.split(
        "/",
        1,
    )

    if not owner or not repo_name:

        raise ValueError(
            "GitHub repo must use OWNER/REPO format."
        )

    # --------------------------------------------------------
    # Clone repository.
    # --------------------------------------------------------

    workspace_root = (
        BASE_PROJECT_PATH
        / "workspaces"
    )

    workspace_root.mkdir(
        parents=True,
        exist_ok=True,
    )

    target = (
        workspace_root
        / repo_name
    )

    if target.exists():

        git_check = subprocess.run(
            [
                "git",
                "rev-parse",
                "--show-toplevel",
            ],
            cwd=str(target),
            capture_output=True,
            text=True,
        )

        if git_check.returncode != 0:

            raise RuntimeError(
                f"Workspace exists but is not a Git repository:\n"
                f"{target}\n"
                "Delete that directory and run the agent again."
            )

        print(
            f"   Using existing workspace:"
            f"\n   {target}"
        )

    else:

        print(
            f"\n📥 Cloning {repo}..."
        )

        clone = subprocess.run(
            [
                "gh",
                "repo",
                "clone",
                repo,
                str(target),
            ],
            cwd=str(
                BASE_PROJECT_PATH
            ),
            capture_output=True,
            text=True,
        )

        if clone.returncode != 0:

            raise RuntimeError(
                "Failed to clone repository:\n"
                + clone.stderr
            )

        print(
            "   Repository cloned successfully."
        )

    REPO_PATH = str(
        target.resolve()
    )

    print(
        f"   Active repository:"
        f"\n   {REPO_PATH}"
    )


# ============================================================
# REPOSITORY STRUCTURE
# ============================================================

def get_repo_structure():
    """
    Return repository files.
    """

    files = []

    excluded_dirs = {
        ".git",
        ".venv",
        "venv",
        "node_modules",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        ".idea",
        ".vscode",
        ".firecrawl",
    }

    for root, dirs, filenames in os.walk(
        REPO_PATH
    ):

        dirs[:] = [
            directory
            for directory in dirs
            if directory not in excluded_dirs
        ]

        for filename in filenames:

            filepath = os.path.relpath(
                os.path.join(
                    root,
                    filename,
                ),
                REPO_PATH,
            )

            files.append(
                filepath
            )

    return sorted(
        files
    )


# ============================================================
# SAFE PATH
# ============================================================

def is_safe_relative_path(
    filepath,
):
    """
    Prevent files from escaping repository root.
    """

    path = Path(
        filepath
    )

    if path.is_absolute():

        return False

    try:

        resolved = (
            Path(REPO_PATH)
            / path
        ).resolve()

        root = Path(
            REPO_PATH
        ).resolve()

        resolved.relative_to(
            root
        )

        return True

    except ValueError:

        return False


# ============================================================
# FILE OPERATIONS
# ============================================================

def read_file(
    filepath,
):
    """
    Read repository file.
    """

    if not is_safe_relative_path(
        filepath
    ):

        return (
            f"Unsafe file path: {filepath}"
        )

    path = (
        Path(REPO_PATH)
        / filepath
    )

    try:

        content = path.read_text(
            encoding="utf-8"
        )

    except FileNotFoundError:

        return (
            f"File not found: {filepath}"
        )

    except UnicodeDecodeError:

        return (
            f"[Binary/non-UTF8 file skipped: {filepath}]"
        )

    if len(content) > MAX_FILE_SIZE:

        return (
            f"[File too large to include: {filepath}]"
        )

    return content


def write_file(
    filepath,
    content,
):
    """
    Write repository file.
    """

    if not is_safe_relative_path(
        filepath
    ):

        raise RuntimeError(
            f"Unsafe file path rejected: {filepath}"
        )

    path = (
        Path(REPO_PATH)
        / filepath
    )

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    path.write_text(
        content,
        encoding="utf-8",
    )


# ============================================================
# COMMAND EXECUTION
# ============================================================

def run_command(
    command,
):
    """
    Run shell command inside active repository.
    """

    result = subprocess.run(
        command,
        shell=True,
        capture_output=True,
        text=True,
        cwd=REPO_PATH,
    )

    return {
        "stdout": result.stdout,
        "stderr": result.stderr,
        "returncode": result.returncode,
    }


# ============================================================
# GIT
# ============================================================

def git_status():
    result = run_command(
        "git status --short"
    )

    return result[
        "stdout"
    ].strip()


def git_diff():
    result = run_command(
        "git diff"
    )

    return result[
        "stdout"
    ]


def git_diff_stat():
    result = run_command(
        "git diff --stat"
    )

    return result[
        "stdout"
    ]


def get_untracked_files():
    result = run_command(
        "git ls-files --others --exclude-standard"
    )

    return [
        line.strip()
        for line in result[
            "stdout"
        ].splitlines()
        if line.strip()
    ]


def show_changes():
    """
    Display tracked and untracked changes.
    """

    print(
        "\n=== GIT STATUS ==="
    )

    status = git_status()

    if status:
        print(status)
    else:
        print(
            "No tracked Git changes."
        )

    stat = git_diff_stat()

    if stat:

        print(
            "\n=== DIFF STAT ==="
        )

        print(stat)

    untracked = (
        get_untracked_files()
    )

    if untracked:

        print(
            "\n=== NEW FILES ==="
        )

        for filepath in untracked:

            print(
                f"  + {filepath}"
            )

    print(
        "\n========================"
    )


# ============================================================
# TEST DETECTION
# ============================================================

def detect_test_command():
    """
    Detect repository test command.
    """

    files = get_repo_structure()

    normalized = {
        f.replace(
            "\\",
            "/",
        )
        for f in files
    }

    # This project's smoke test.
    if "test_omniroute.py" in normalized:

        return (
            "python test_omniroute.py"
        )

    test_files = [
        f
        for f in normalized
        if (
            Path(f).name.startswith(
                "test_"
            )
            and f.endswith(".py")
        )
    ]

    if test_files:

        return (
            "python -m pytest "
            + " ".join(
                f'"{f}"'
                for f in test_files
            )
        )

    if (
        Path(
            REPO_PATH,
            "pytest.ini",
        ).exists()
        or Path(
            REPO_PATH,
            "setup.cfg",
        ).exists()
    ):

        return "python -m pytest"

    pyproject = Path(
        REPO_PATH,
        "pyproject.toml",
    )

    if pyproject.exists():

        content = read_file(
            "pyproject.toml"
        )

        if (
            "[tool.pytest"
            in content
        ):

            return "python -m pytest"

    package_json = Path(
        REPO_PATH,
        "package.json",
    )

    if package_json.exists():

        return "npm test"

    return None


# ============================================================
# TESTS
# ============================================================

def run_tests():
    """
    Run detected repository tests.
    """

    print(
        "\n🧪 Running tests..."
    )

    command = (
        detect_test_command()
    )

    if not command:

        print(
            "⚠️ No recognized test command found."
        )

        return {
            "passed": True,
            "skipped": True,
            "output": (
                "No recognized test command."
            ),
        }

    print(
        f"   Command: {command}"
    )

    result = run_command(
        command
    )

    output = (
        result["stdout"]
        + "\n"
        + result["stderr"]
    ).strip()

    if output:
        print(output)

    if result["returncode"] == 0:

        print(
            "\n✅ Tests passed."
        )

        return {
            "passed": True,
            "skipped": False,
            "output": output,
        }

    print(
        f"\n❌ Tests failed "
        f"(exit code {result['returncode']})."
    )

    return {
        "passed": False,
        "skipped": False,
        "output": output,
    }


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
    Ask OmniRoute to repair a failed implementation.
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
):
    """
    Create a clean feature branch.
    """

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
):
    """
    Stage all changes and commit.
    """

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
):
    """
    Push feature branch.
    """

    print(
        f"\n🚀 Pushing branch: {branch_name}"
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
):
    """
    Create GitHub Pull Request.
    """

    print(
        "\n🔀 Creating Pull Request..."
    )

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
        cwd=REPO_PATH,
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
):
    """
    Complete GitHub Issue → PR workflow.
    """

    # --------------------------------------------------------
    # 1. FETCH ISSUE
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # 2. PREPARE REPOSITORY
    # --------------------------------------------------------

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

    print(
        f"   Found {len(available_files)} files."
    )

    if not available_files:

        raise RuntimeError(
            "No repository files found."
        )

    # --------------------------------------------------------
    # 4. PLAN
    # --------------------------------------------------------

    print(
        "\n4. Analyzing issue with OmniRoute..."
    )

    analysis_prompt = f"""
You are an expert software engineer analyzing a GitHub issue.

ISSUE TITLE:
{issue['title']}

ISSUE BODY:
{issue_body}

ACTUAL REPOSITORY FILES:
{structure}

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

    print(
        "\n6. Generating code/documentation "
        "with OmniRoute..."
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

    # --------------------------------------------------------
    # 7. APPLY
    # --------------------------------------------------------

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

        final_test = run_tests()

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

            return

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

        changes = repaired[
            "changes"
        ]

        pr_description = repaired[
            "pr_description"
        ]

        apply_changes(
            changes
        )

    if not final_test[
        "passed"
    ]:

        print(
            "\n❌ Tests failed."
        )

        return

    # --------------------------------------------------------
    # 10. FINAL REVIEW
    # --------------------------------------------------------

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

        return

    # --------------------------------------------------------
    # 12. AUTONOMOUS PR
    # --------------------------------------------------------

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
using OmniRoute / {MODEL}

Closes #{issue_number}
"""

    pr_url = create_pr(
        repo,
        issue_number,
        branch_name,
        pr_title,
        pr_body,
    )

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
        " Powered by OmniRoute"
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