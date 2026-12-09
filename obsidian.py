"""
Obsidian Second Brain Layer for GitHub Coding Agent.

Stores execution runs, steps, tool calls, model calls, decisions, errors, and results
as interconnected Markdown notes inside an Obsidian Vault.

Architecture & Knowledge Graph Schema:
  GitHub Coding Agent (server.py)
             ↓
     Agent Orchestrator
             ↓
   Planner → Coder → Tester → Reviewer
     ↓         ↓       ↓         ↓
  LLM Call Tool Call GitHub  Tool Call
     └─────────┴───────┴─────────┘
               ↓
     Second Brain Layer (Obsidian Vault)
               ↓
          Graph View
     Agent → Step → Tool
       ↓       ↓
     Model   Decision
       ↓       ↓
    Result ← Error
"""

import os
import re
import json
from datetime import datetime
from pathlib import Path


class ObsidianBrain:
    def __init__(self, vault_path=None, enabled=True):
        if vault_path:
            self.vault_path = Path(vault_path)
        else:
            env_path = os.environ.get("OBSIDIAN_VAULT_PATH")
            if env_path:
                self.vault_path = Path(env_path)
            else:
                # Default vault directory inside project
                self.vault_path = Path(__file__).parent / "obsidian_vault"

        self.enabled = enabled and (os.environ.get("OBSIDIAN_ENABLED", "true").lower() == "true")
        if self.enabled:
            self._ensure_folders()
            self.init_core_nodes()

    def _ensure_folders(self):
        """Ensure vault subdirectories exist."""
        subdirs = [
            "Agents",
            "Steps",
            "LLM_Calls",
            "Tools",
            "GitHub",
            "Decisions",
            "Errors",
            "Results",
            "Models",
        ]
        self.vault_path.mkdir(parents=True, exist_ok=True)
        for folder in subdirs:
            (self.vault_path / folder).mkdir(parents=True, exist_ok=True)

    def _write_note(self, relative_path, title, frontmatter, body):
        """Write a Markdown file into the vault with YAML frontmatter."""
        if not self.enabled:
            return

        file_path = self.vault_path / relative_path
        file_path.parent.mkdir(parents=True, exist_ok=True)

        fm_lines = ["---"]
        for key, value in frontmatter.items():
            if isinstance(value, list):
                fm_lines.append(f"{key}:")
                for item in value:
                    fm_lines.append(f"  - {item}")
            else:
                fm_lines.append(f"{key}: {json.dumps(value)}")
        fm_lines.append("---")

        content = "\n".join(fm_lines) + f"\n\n# {title}\n\n" + body.strip() + "\n"
        file_path.write_text(content, encoding="utf-8")
        return file_path

    def init_core_nodes(self):
        """Initialize core root nodes in the Obsidian vault."""
        # 1. Root Index Note
        self._write_note(
            "00 - Index.md",
            "Second Brain Knowledge Graph Index",
            {
                "type": "index",
                "tags": ["second-brain", "index", "github-coding-agent"],
                "created": datetime.now().isoformat(),
            },
            """
Welcome to the **Second Brain Knowledge Graph** for **GitHub Coding Agent**.

This Obsidian vault automatically indexes all agent executions, planner/coder/tester/reviewer steps, LLM calls, tool uses, decisions, errors, and GitHub actions.

## 📌 Core Nodes
- [[GitHub Coding Agent]] - Main System Entry
- [[Agent Orchestrator]] - Pipeline Manager (Planner → Coder → Tester → Reviewer)
- [[Tools Overview]] - Registered Tools & Functions
- [[Models Overview]] - Configured LLM Models

## 🕸️ Graph View Quick Connections
- [[Agents]] | [[Steps]] | [[LLM_Calls]] | [[Tools]] | [[GitHub]] | [[Decisions]] | [[Errors]] | [[Results]]
"""
        )

        # 2. GitHub Coding Agent Node
        self._write_note(
            "GitHub Coding Agent.md",
            "GitHub Coding Agent System",
            {
                "type": "agent_system",
                "tags": ["agent", "system"],
                "server": "server.py",
                "engine": "agent.py",
            },
            """
# GitHub Coding Agent
High-level system note representing `server.py` and `agent.py`.

## Connections
- Drives: [[Agent Orchestrator]]
- Stores Knowledge In: [[00 - Index]]
- Integrates With: [[Tools Overview]] | [[Models Overview]]
"""
        )

        # 3. Agent Orchestrator Node
        self._write_note(
            "Agent Orchestrator.md",
            "Agent Orchestrator Pipeline",
            {
                "type": "orchestrator",
                "tags": ["orchestrator", "pipeline"],
                "stages": ["Planner", "Coder", "Tester", "Reviewer"],
            },
            """
# Agent Orchestrator
Coordinates autonomous coding workflows across 4 core stages:

1. **Planner**: Analyzes GitHub issue and repo structure -> [[Step - Planner]]
2. **Coder**: Generates code implementations & modifications -> [[Step - Coder]]
3. **Tester**: Runs test suites & triggers auto-repair on failure -> [[Step - Tester]]
4. **Reviewer**: Inspects diffs, commits, pushes, & creates PR -> [[Step - Reviewer]]

## Connected Orchestrations
- Driven By: [[GitHub Coding Agent]]
"""
        )

        # 4. Tools Overview
        self._write_note(
            "Tools/Tools Overview.md",
            "Tools Overview",
            {
                "type": "tool_index",
                "tags": ["tools", "index"],
            },
            """
# Registered Agent Tools

- [[Tool - read_file]] - Safe file reading from repository
- [[Tool - write_file]] - Code & documentation generation
- [[Tool - run_command]] - Shell command execution
- [[Tool - run_tests]] - Automated test suite executor & detector
- [[Tool - git]] - Git branching, diff, status, commit, push
- [[Tool - gh_cli]] - GitHub CLI integration (issues, PRs, repos)
"""
        )

        # 5. Tool Nodes
        tools = [
            ("Tool - read_file", "Reads source files with path safety checks."),
            ("Tool - write_file", "Writes file content to workspace."),
            ("Tool - run_command", "Executes terminal commands in workspace."),
            ("Tool - run_tests", "Detects & runs pytest or npm test."),
            ("Tool - git", "Handles git status, diff, branch, commit, and push."),
            ("Tool - gh_cli", "Interacts with GitHub API for issues and pull requests."),
        ]
        for name, desc in tools:
            self._write_note(
                f"Tools/{name}.md",
                name,
                {"type": "tool", "tags": ["tool"]},
                f"## Description\n{desc}\n\n## Parent\nConnected to [[Tools Overview]]"
            )

        # 6. Models Overview
        self._write_note(
            "Models/Models Overview.md",
            "Models Overview",
            {"type": "model_index", "tags": ["models", "index"]},
            """
# LLM Models Index

- [[Model - auto_best-free]] - Default OmniRoute Auto-Selector
- [[Model - Claude 3.5 Sonnet]] - High performance reasoning
"""
        )

    def log_run_start(self, repo, issue_number, issue_title, issue_body):
        """Log the start of an autonomous solve job."""
        if not self.enabled:
            return None

        clean_repo = repo.replace("/", "_")
        run_id = f"Run_{clean_repo}_issue_{issue_number}"
        repo_node = f"GitHub Repo - {clean_repo}"
        issue_node = f"GitHub Issue - {clean_repo}_issue_{issue_number}"

        # Write Repo Note
        self._write_note(
            f"GitHub/{repo_node}.md",
            repo_node,
            {
                "type": "github_repo",
                "repo": repo,
                "tags": ["github", "repo"],
            },
            f"Repository note for **{repo}**.\n\nConnected to [[Agent Orchestrator]] and [[00 - Index]]."
        )

        # Write Issue Note
        self._write_note(
            f"GitHub/{issue_node}.md",
            issue_node,
            {
                "type": "github_issue",
                "repo": repo,
                "issue_number": issue_number,
                "title": issue_title,
                "tags": ["github", "issue"],
            },
            f"## Issue #{issue_number}: {issue_title}\n\n### Body\n{issue_body or 'No body provided'}\n\nConnected to [[{repo_node}]]"
        )

        # Write Run Note
        timestamp = datetime.now().isoformat()
        self._write_note(
            f"Agents/{run_id}.md",
            f"Execution Run #{issue_number} ({repo})",
            {
                "type": "run",
                "run_id": run_id,
                "repo": repo,
                "issue_number": issue_number,
                "status": "running",
                "started_at": timestamp,
                "tags": ["run", "execution"],
            },
            f"""
# Execution Run: {repo} #{issue_number}

## Metadata
- **Status**: ⏳ Running
- **Started**: {timestamp}
- **Target Repo**: [[{repo_node}]]
- **Target Issue**: [[{issue_node}]]
- **Orchestrator**: [[Agent Orchestrator]]

## Pipeline Graph Nodes
- Step 1 (Planner): [[Step - Planner - {clean_repo}_issue_{issue_number}]]
- Step 2 (Coder): [[Step - Coder - {clean_repo}_issue_{issue_number}]]
- Step 3 (Tester): [[Step - Tester - {clean_repo}_issue_{issue_number}]]
- Step 4 (Reviewer): [[Step - Reviewer - {clean_repo}_issue_{issue_number}]]
"""
        )
        return run_id

    def log_planner_step(self, repo, issue_number, approach, files_to_read, model_name):
        """Log Planner step, LLM Call node, and Decision node."""
        if not self.enabled:
            return

        clean_repo = repo.replace("/", "_")
        run_id = f"Run_{clean_repo}_issue_{issue_number}"
        step_id = f"Step - Planner - {clean_repo}_issue_{issue_number}"
        llm_id = f"LLM Call - Planner - {clean_repo}_issue_{issue_number}"
        decision_id = f"Decision - Approach - {clean_repo}_issue_{issue_number}"
        model_node = f"Model - {model_name.replace('/', '_')}"

        # Write Model Node if not exists
        self._write_note(
            f"Models/{model_node}.md",
            model_node,
            {"type": "model", "model_name": model_name, "tags": ["model"]},
            f"Model representation for **{model_name}**.\n\nConnected to [[Models Overview]]."
        )

        # Write LLM Call Node
        self._write_note(
            f"LLM_Calls/{llm_id}.md",
            llm_id,
            {
                "type": "llm_call",
                "stage": "Planner",
                "model": model_name,
                "tags": ["llm_call", "planner"],
            },
            f"## LLM Call: Planner Stage\n\nExecuted using [[{model_node}]].\nConnected to [[{step_id}]]."
        )

        # Write Decision Node
        files_wiki = "\n".join([f"- `[[Tool - read_file]]` -> `{f}`" for f in files_to_read])
        self._write_note(
            f"Decisions/{decision_id}.md",
            decision_id,
            {
                "type": "decision",
                "stage": "Planner",
                "tags": ["decision", "planner"],
            },
            f"## Proposed Solution Approach\n\n{approach}\n\n### Selected Target Files\n{files_wiki}\n\nConnected to [[{step_id}]]."
        )

        # Write Step Node
        self._write_note(
            f"Steps/{step_id}.md",
            step_id,
            {
                "type": "step",
                "stage": "Planner",
                "status": "completed",
                "tags": ["step", "planner"],
            },
            f"""
# Stage 1: Planner

The Planner analyzed the issue and repository structure to form a strategy.

## Connections
- Parent Run: [[{run_id}]]
- Invoked Model: [[{model_node}]]
- Invoked LLM Call: [[{llm_id}]]
- Generated Decision: [[{decision_id}]]
- Tool Used: [[Tool - read_file]]
"""
        )

    def log_coder_step(self, repo, issue_number, changes, pr_description, model_name, attempt=0):
        """Log Coder step, file modification tools, and LLM call."""
        if not self.enabled:
            return

        clean_repo = repo.replace("/", "_")
        run_id = f"Run_{clean_repo}_issue_{issue_number}"
        step_suffix = f"Attempt_{attempt}" if attempt > 0 else "Initial"
        step_id = f"Step - Coder {step_suffix} - {clean_repo}_issue_{issue_number}"
        llm_id = f"LLM Call - Coder {step_suffix} - {clean_repo}_issue_{issue_number}"
        decision_id = f"Decision - Implementation {step_suffix} - {clean_repo}_issue_{issue_number}"
        model_node = f"Model - {model_name.replace('/', '_')}"

        # LLM Call
        self._write_note(
            f"LLM_Calls/{llm_id}.md",
            llm_id,
            {
                "type": "llm_call",
                "stage": "Coder",
                "attempt": attempt,
                "model": model_name,
                "tags": ["llm_call", "coder"],
            },
            f"## LLM Call: Coder Stage ({step_suffix})\n\nExecuted using [[{model_node}]].\nConnected to [[{step_id}]]."
        )

        # Decision / Changes summary
        changes_summary = "\n".join([f"- `[[Tool - write_file]]` -> `{c['path']}`" for c in changes])
        self._write_note(
            f"Decisions/{decision_id}.md",
            decision_id,
            {
                "type": "decision",
                "stage": "Coder",
                "tags": ["decision", "coder"],
            },
            f"## Implementation Strategy\n\n{pr_description}\n\n### Applied Changes\n{changes_summary}\n\nConnected to [[{step_id}]]."
        )

        # Coder Step Node
        self._write_note(
            f"Steps/{step_id}.md",
            step_id,
            {
                "type": "step",
                "stage": "Coder",
                "attempt": attempt,
                "status": "completed",
                "tags": ["step", "coder"],
            },
            f"""
# Stage 2: Coder ({step_suffix})

Generates file modifications and writes changes to the workspace.

## Connections
- Parent Run: [[{run_id}]]
- Invoked Model: [[{model_node}]]
- Invoked LLM Call: [[{llm_id}]]
- Decision / Implementation: [[{decision_id}]]
- Tools Used: [[Tool - write_file]], [[Tool - git]]
"""
        )

    def log_tester_step(self, repo, issue_number, test_result, attempt=0):
        """Log Tester step, tool call, and Result or Error node."""
        if not self.enabled:
            return

        clean_repo = repo.replace("/", "_")
        run_id = f"Run_{clean_repo}_issue_{issue_number}"
        attempt_suffix = f"Attempt_{attempt}" if attempt > 0 else "Initial"
        step_id = f"Step - Tester {attempt_suffix} - {clean_repo}_issue_{issue_number}"

        passed = test_result.get("passed", False)
        output = test_result.get("output", "")

        if passed:
            result_id = f"Result - Tests Passed {attempt_suffix} - {clean_repo}_issue_{issue_number}"
            self._write_note(
                f"Results/{result_id}.md",
                result_id,
                {
                    "type": "result",
                    "status": "success",
                    "tags": ["result", "success", "tests"],
                },
                f"## Tests Passed Successfully!\n\n```text\n{output[:1000]}\n```\n\nConnected to [[{step_id}]] and [[{run_id}]]."
            )
            error_link = "None (Passed)"
        else:
            error_id = f"Error - Test Failure {attempt_suffix} - {clean_repo}_issue_{issue_number}"
            self._write_note(
                f"Errors/{error_id}.md",
                error_id,
                {
                    "type": "error",
                    "stage": "Tester",
                    "tags": ["error", "test_failure"],
                },
                f"## Test Failure Output\n\n```text\n{output[:2000]}\n```\n\nTriggers repair workflow -> [[Step - Coder Attempt_{attempt + 1} - {clean_repo}_issue_{issue_number}]]\nConnected to [[{step_id}]]."
            )
            result_id = f"Result - Tests Failed {attempt_suffix} - {clean_repo}_issue_{issue_number}"
            self._write_note(
                f"Results/{result_id}.md",
                result_id,
                {
                    "type": "result",
                    "status": "failed",
                    "tags": ["result", "failure"],
                },
                f"## Test Suite Failed\n\nLinked Error: [[{error_id}]]\nConnected to [[{step_id}]]."
            )
            error_link = f"[[{error_id}]]"

        # Step Node
        self._write_note(
            f"Steps/{step_id}.md",
            step_id,
            {
                "type": "step",
                "stage": "Tester",
                "passed": passed,
                "tags": ["step", "tester"],
            },
            f"""
# Stage 3: Tester ({attempt_suffix})

Runs automated tests via pytest or project test runner.

## Connections
- Parent Run: [[{run_id}]]
- Tool Used: [[Tool - run_tests]]
- Result Node: [[{result_id}]]
- Error Node: {error_link}
"""
        )

    def log_reviewer_step(self, repo, issue_number, branch_name, pr_url, success=True):
        """Log Reviewer step, GitHub PR node, and final Run Result."""
        if not self.enabled:
            return

        clean_repo = repo.replace("/", "_")
        run_id = f"Run_{clean_repo}_issue_{issue_number}"
        step_id = f"Step - Reviewer - {clean_repo}_issue_{issue_number}"
        pr_node = f"GitHub PR - {clean_repo}_pr_{issue_number}"
        final_result_id = f"Result - Final - {clean_repo}_issue_{issue_number}"

        if success and pr_url:
            self._write_note(
                f"GitHub/{pr_node}.md",
                pr_node,
                {
                    "type": "github_pr",
                    "url": pr_url,
                    "branch": branch_name,
                    "tags": ["github", "pr"],
                },
                f"## Pull Request Created\n- **Branch**: `{branch_name}`\n- **URL**: [{pr_url}]({pr_url})\n\nConnected to [[{step_id}]] and [[GitHub Repo - {clean_repo}]]."
            )

            self._write_note(
                f"Results/{final_result_id}.md",
                final_result_id,
                {
                    "type": "result",
                    "status": "completed_success",
                    "tags": ["result", "final_success"],
                },
                f"## Run Completed Successfully! 🎉\n\nPull Request is ready at [[{pr_node}]].\nConnected to [[{run_id}]]."
            )
        else:
            self._write_note(
                f"Results/{final_result_id}.md",
                final_result_id,
                {
                    "type": "result",
                    "status": "completed_failed",
                    "tags": ["result", "final_failure"],
                },
                f"## Run Finished with Failure\n\nConnected to [[{run_id}]]."
            )

        self._write_note(
            f"Steps/{step_id}.md",
            step_id,
            {
                "type": "step",
                "stage": "Reviewer",
                "status": "completed" if success else "failed",
                "tags": ["step", "reviewer"],
            },
            f"""
# Stage 4: Reviewer

Reviews diffs, creates feature branch, commits, pushes, and creates Pull Request.

## Connections
- Parent Run: [[{run_id}]]
- Tools Used: [[Tool - git]], [[Tool - gh_cli]]
- Created PR: [[{pr_node}]]
- Final Result: [[{final_result_id}]]
"""
        )

        # Update parent Run Note to completed
        run_file = self.vault_path / f"Agents/{run_id}.md"
        if run_file.exists():
            content = run_file.read_text(encoding="utf-8")
            content = content.replace("⏳ Running", "✅ Completed" if success else "❌ Failed")
            run_file.write_text(content, encoding="utf-8")

    def get_graph_data(self):
        """
        Parse Markdown notes in the Obsidian Vault to extract Graph Nodes and Edges
        for visualization in the web dashboard.
        """
        if not self.vault_path.exists():
            return {"nodes": [], "edges": []}

        nodes = []
        edges = []
        node_ids = set()

        category_colors = {
            "index": "#8b5cf6",
            "agent_system": "#6366f1",
            "orchestrator": "#3b82f6",
            "run": "#06b6d4",
            "step": "#10b981",
            "llm_call": "#ec4899",
            "tool": "#f59e0b",
            "tool_index": "#f59e0b",
            "model": "#a855f7",
            "model_index": "#a855f7",
            "decision": "#84cc16",
            "error": "#ef4444",
            "result": "#22c55e",
            "github": "#64748b",
            "github_repo": "#64748b",
            "github_issue": "#0284c7",
            "github_pr": "#16a34a",
        }

        for root, _, files in os.walk(self.vault_path):
            for file in files:
                if not file.endswith(".md"):
                    continue

                full_path = Path(root) / file
                rel_path = full_path.relative_to(self.vault_path).as_posix()
                node_id = file[:-3]  # Strip .md

                try:
                    content = full_path.read_text(encoding="utf-8")
                except Exception:
                    continue

                # Parse Frontmatter
                node_type = "note"
                if content.startswith("---"):
                    try:
                        parts = content.split("---", 2)
                        if len(parts) >= 3:
                            fm_text = parts[1]
                            for line in fm_text.splitlines():
                                if line.startswith("type:"):
                                    node_type = line.split(":", 1)[1].strip().strip('"').strip("'")
                    except Exception:
                        pass

                color = category_colors.get(node_type, "#94a3b8")

                if node_id not in node_ids:
                    node_ids.add(node_id)
                    nodes.append({
                        "id": node_id,
                        "label": node_id,
                        "type": node_type,
                        "path": rel_path,
                        "color": color,
                    })

                # Extract WikiLinks [[Target Note]]
                wikilinks = re.findall(r"\[\[([^\]\|]+)(?:\|[^\]]+)?\]\]", content)
                for target in wikilinks:
                    target_id = target.strip()
                    edges.append({
                        "source": node_id,
                        "target": target_id,
                    })

        return {"nodes": nodes, "edges": edges}

    def get_vault_summary(self):
        """Get summary metrics of the Obsidian Vault."""
        graph = self.get_graph_data()
        return {
            "vault_path": str(self.vault_path.resolve()),
            "enabled": self.enabled,
            "total_notes": len(graph["nodes"]),
            "total_edges": len(graph["edges"]),
        }


# Global singleton instance
brain = ObsidianBrain()
