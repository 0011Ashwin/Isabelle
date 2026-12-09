# Project Isabelle

## Autonomous GitHub Coding Agent with an Obsidian Second Brain

**Academic Project Report**  
**Programme:** Bachelor of Computer Application + Master of Computer Application (BCA + MCA)  
**Student:** Ashwin Mehta  
**Enrollment Number:** 007  
**Project Guide:** Prof. Prasanna Jha  
**Institution:** Amity Institute of Information Technology, Amity University Patna  
**Session:** 2023–2028  

---

## Document Information

| Item | Details |
|---|---|
| Project title | Autonomous GitHub Coding Agent with Obsidian Second Brain |
| Short name | Project Isabelle |
| Repository | `Github-coding-agent/` |
| Primary backend | Python, FastAPI, Uvicorn |
| Primary frontend | React, Vite |
| Model integration | OmniRoute-compatible OpenAI/Anthropic endpoint |
| Source control integration | GitHub CLI (`gh`) |
| Knowledge layer | Obsidian-compatible Markdown vault |
| Report type | Major academic project report |
| Version | 1.0 |

---

# Abstract

Project Isabelle is an autonomous software-engineering agent designed to automate the repetitive
workflow between a GitHub Issue and a reviewable Pull Request. In a conventional development
process, a developer must read an issue, understand the target repository, identify relevant files,
prepare an implementation plan, write code, execute tests, repair failures, create a branch, commit
the changes, push the branch and open a Pull Request. Each stage requires context switching and the
resulting decisions are often distributed across issue comments, terminal history, editor state and
commit messages.

Isabelle coordinates this complete workflow through a staged agent orchestrator. It retrieves issue
and repository information using the GitHub CLI, asks a large language model to prepare a
repository-aware plan, reads only the relevant project files, generates complete file changes,
applies the changes inside a guarded workspace and executes the repository's detected test command.
When tests fail, the failure output is returned to the model through an automatic repair loop. The
agent repeats the repair and test process until the tests pass or a configured repair limit is
reached. A successful run can create a branch, commit the changes, push the branch and open a Pull
Request.

The defining feature of the system is its Obsidian Second Brain. Isabelle records every important
event as a connected Markdown note: an execution run, workflow stage, model call, tool call,
decision, error, result, repository, issue and Pull Request. Obsidian WikiLinks connect the notes,
creating a transparent and persistent knowledge graph. The graph can be opened in Obsidian or
viewed through the React dashboard as an interactive visual representation of the agent's work.

The system combines a FastAPI backend, Server-Sent Events for live progress, a React dashboard,
safe path-guarded file operations, GitHub CLI integration, model routing, test execution and
structured Markdown logging. The result is a developer-first automation system that improves
repeatability and observability while preserving human review as the final control point.

**Keywords:** autonomous agent, GitHub, Pull Request automation, large language model, FastAPI,
React, Obsidian, knowledge graph, automated testing, self-repair.

---

# Acknowledgement

I express my sincere gratitude to Amity University Patna and the Amity Institute of Information
Technology for providing the academic environment, resources and encouragement required to
complete this project.

I am especially thankful to my Project Guide, **Prof. Prasanna Jha**, for valuable guidance,
technical suggestions and continuous support throughout the planning, implementation and
documentation of Project Isabelle. I also acknowledge the support and encouragement of the faculty
members of the institute.

Finally, I thank my parents, family and friends for their patience, motivation and encouragement.
Their support made it possible to continue the project through the design, coding, testing and
documentation stages.

**Ashwin Mehta**  
Enrollment Number: **007**

---

# Table of Contents

1. [Introduction](#chapter-1-introduction)
2. [Literature Review](#chapter-2-literature-review)
3. [System Analysis](#chapter-3-system-analysis)
4. [System Design and Architecture](#chapter-4-system-design-and-architecture)
5. [System Requirements](#chapter-5-system-requirements)
6. [Implementation](#chapter-6-implementation)
7. [Results and Discussion](#chapter-7-results-and-discussion)
8. [Conclusion and Future Enhancement](#chapter-8-conclusion-and-future-enhancement)
9. [References](#references)
10. [Appendix A: API Reference](#appendix-a-api-reference)
11. [Appendix B: Configuration Reference](#appendix-b-configuration-reference)
12. [Appendix C: User Workflow Checklist](#appendix-c-user-workflow-checklist)
13. [Appendix D: Data and Knowledge-Graph Schema](#appendix-d-data-and-knowledge-graph-schema)

## List of Figures

| Figure | Title |
|---|---|
| Figure 4.1 | High-level system architecture |
| Figure 4.2 | Autonomous Issue-to-Pull-Request workflow |
| Figure 4.3 | Automatic test-repair loop |
| Figure 4.4 | Obsidian Second Brain graph schema |

## List of Tables

| Table | Title |
|---|---|
| Table 1.1 | Project objectives |
| Table 3.1 | Functional requirements |
| Table 3.2 | Non-functional requirements |
| Table 3.3 | Stakeholder and user needs |
| Table 4.1 | Main system components |
| Table 4.2 | Workflow stages and outputs |
| Table 5.1 | Hardware requirements |
| Table 5.2 | Software requirements |
| Table 6.1 | Backend modules |
| Table 6.2 | Frontend modules |
| Table 7.1 | Representative test scenarios |
| Table 7.2 | Advantages and limitations |
| Table A.1 | API endpoints |
| Table B.1 | Configuration variables |
| Table D.1 | Knowledge-graph note types |

---

# Chapter 1: Introduction

## 1.1 Background

Software development is a process of continuous change. A project may receive bug reports,
feature requests, documentation tasks, refactoring requests and operational improvements every
day. The work required to resolve an issue is often technically valuable but operationally
repetitive. A developer must move between an issue tracker, source files, a terminal, test output,
Git and a Pull Request interface.

The individual activities are not independent. An issue must be understood before files can be
selected. Files must be read before a useful change can be planned. A change must be tested before
it is delivered. A test failure must be interpreted in the context of the change, and the final
Pull Request should contain enough explanation for another developer to review it.

Large language models can assist with code understanding and generation, but a code suggestion
alone does not complete the engineering task. A useful autonomous coding system must coordinate
context gathering, planning, file modification, testing, failure recovery and delivery. It must
also make its actions observable, because a developer needs to know what the system changed and
why it changed it.

Project Isabelle was developed to address this complete problem. It is not only a code generator.
It is a workflow coordinator that combines a model with repository tools, GitHub operations,
testing and a persistent engineering memory.

## 1.2 Problem Statement

The traditional Issue-to-Pull-Request process has five important weaknesses:

1. **Repeated manual work:** Developers repeatedly perform the same repository inspection,
   implementation and delivery steps.
2. **Context switching:** Information is divided among GitHub, an editor, a terminal and local
   notes.
3. **Inconsistent failure recovery:** Test failures are repaired manually and the repair history is
   rarely preserved in a structured form.
4. **Limited operational memory:** A commit describes the final change but may not describe the
   planning decisions, rejected approaches or repair attempts.
5. **Difficult reproducibility:** Another developer cannot always reconstruct the complete path from
   the original issue to the final Pull Request.

The project therefore asks:

> How can an autonomous software agent perform a controlled Issue-to-Pull-Request workflow while
> preserving enough context, validation evidence and decision history for a human engineer to review
> the result?

## 1.3 Aim of the Project

The aim of Project Isabelle is to design and implement a developer-first autonomous agent that
converts a GitHub Issue into a tested and reviewable Pull Request, while recording the complete
execution as an Obsidian-compatible knowledge graph.

## 1.4 Objectives

| Objective | Detailed description |
|---|---|
| O1 | Retrieve GitHub issues and repository metadata through a standard command-line interface. |
| O2 | Generate a structured implementation plan using repository-aware model prompts. |
| O3 | Read relevant project files without allowing access outside the active workspace. |
| O4 | Apply complete generated file changes and preserve the original project structure. |
| O5 | Detect and execute an appropriate test command for the target repository. |
| O6 | Feed test failures back into an automatic repair loop with a bounded attempt count. |
| O7 | Create a branch, commit, push and Pull Request after successful validation. |
| O8 | Record stages, tools, model calls, decisions, errors and results as linked Markdown notes. |
| O9 | Stream live progress to a browser dashboard using Server-Sent Events. |

## 1.5 Scope

The scope includes local development repositories accessible through Git and GitHub CLI, Python
backend orchestration, React dashboard functionality, compatible model endpoints, automated test
execution, Markdown-based graph storage and Pull Request delivery.

The scope does not include unrestricted production deployment, autonomous merging without review,
secret discovery, bypassing repository permissions or guaranteeing that a generated change is
correct for every programming language. The system is designed to assist a human engineering
process, not to remove code review.

## 1.6 Significance

The project is significant for three reasons. First, it demonstrates how a model can be connected
to real engineering tools rather than used as an isolated chat interface. Second, it treats testing
as part of the autonomous loop instead of an optional final step. Third, it preserves an explicit
memory of the run so that the process is inspectable and useful for future work.

---

# Chapter 2: Literature Review

## 2.1 AI-Assisted Software Engineering

AI-assisted software engineering tools commonly provide code completion, natural-language
explanations, test generation, refactoring suggestions and conversational repository search. These
capabilities reduce the time required to understand and modify source code. However, the developer
usually remains responsible for moving between tools, executing tests and preparing the final
delivery.

Project Isabelle extends AI assistance into an agent workflow. The model is used for planning,
implementation and repair, while deterministic tools are used for repository access, file writing,
test execution and GitHub delivery. This separation is important: the model proposes actions, but
the orchestrator controls where and how those actions are performed.

## 2.2 Autonomous Agents

An autonomous agent observes an environment, reasons about a goal, chooses actions and evaluates
the results of those actions. In a software repository, the environment includes files, commands,
test output, Git state and remote issue information.

Isabelle follows a staged agent design:

- The **Planner** interprets the issue and identifies relevant files.
- The **Coder** generates implementation content and Pull Request information.
- The **Tester** executes the target repository's test command.
- The **Reviewer and delivery stages** prepare the branch and record the result.

The stages are intentionally explicit rather than hidden inside one large model prompt. Explicit
stages make it possible to log inputs and outputs, validate model markers and stop the process
when a safety or quality condition is not met.

## 2.3 Tool-Using Language Models

A language model is useful for reasoning over natural-language requirements and source code, but
it cannot safely replace operating-system controls. Isabelle therefore uses tools for file reads,
file writes, shell commands and GitHub CLI commands. The model output is parsed into a constrained
representation before it is applied.

The implementation protocol uses markers such as:

```text
<<<APPROACH_START>>>
...
<<<APPROACH_END>>>

<<<FILES_START>>>
path/to/file.py
<<<FILES_END>>>

<<<FILE_START>>> PATH: path/to/file.py
...
<<<FILE_END>>>
```

Marker-based parsing does not solve all model reliability problems, but it gives the orchestrator
a clear contract. A response that does not contain the expected markers can be rejected and
retried instead of being interpreted as a successful change.

## 2.4 Automated Testing and Self-Repair

Testing provides feedback about whether a generated implementation is compatible with the target
project. The repair loop in Isabelle is based on a simple control principle: a failed test run is
not silently accepted. The output is stored, supplied to a repair prompt and followed by another
test run.

The repair process is bounded by `MAX_REPAIR_ATTEMPTS`. A bounded loop protects the user from
unlimited model calls and prevents a failing repository from causing an indefinite workflow.

## 2.5 Knowledge Graphs and Second-Brain Systems

A knowledge graph represents entities and relationships. In Isabelle, an execution run is related
to an issue and repository. The run is connected to its Planner, Coder, Tester and Reviewer stages.
Each stage can link to model calls, tools, decisions, errors and results.

Markdown is used instead of an opaque database because Markdown is portable, readable and directly
supported by Obsidian. WikiLinks provide simple relationships:

```markdown
Related run: [[Agent Run - issue 42]]
Model used: [[Model - auto]]
Failure: [[Error - pytest failure 01]]
```

The result is an operational memory that can be inspected manually, indexed by scripts or
visualized in the dashboard.

## 2.6 Research Gap

Existing AI coding assistants are effective at producing suggestions, but an engineering workflow
also requires validation, delivery controls and memory. Project Isabelle addresses this gap by
combining model reasoning with deterministic tools, a test-and-repair loop and a persistent
knowledge graph.

---

# Chapter 3: System Analysis

## 3.1 Existing System

In the existing manual approach, a developer receives or creates a GitHub Issue, opens the
repository, searches for relevant files, implements a change, runs tests, investigates failures,
creates a branch and submits a Pull Request. The process depends on the developer remembering
which files were inspected, why a particular approach was selected and which test commands were
executed.

Manual development remains necessary for complex decisions, but repeated operational work can be
automated. A suitable system should automate mechanical work without hiding the process from the
developer.

## 3.2 Proposed System

The proposed system contains a dashboard, an orchestration engine, a model integration layer,
repository tools, GitHub operations and a Second Brain. It accepts a repository and issue as
input, creates an isolated workspace and performs a controlled sequence of stages.

The system produces:

1. A plan describing the proposed approach.
2. A set of generated file changes.
3. Test output and repair history.
4. A branch and commit when the workflow succeeds.
5. A Pull Request description.
6. Linked Markdown notes describing the entire run.

## 3.3 Functional Requirements

| ID | Requirement | Acceptance condition |
|---|---|---|
| FR-01 | Issue retrieval | The system loads the issue title, body and metadata. |
| FR-02 | Repository preparation | The target repository is available in a managed workspace. |
| FR-03 | Structure inspection | The agent can list relevant files while skipping build and vendor directories. |
| FR-04 | Planning | The Planner returns a validated approach and file list. |
| FR-05 | Context reading | Selected files are read with size and path restrictions. |
| FR-06 | Implementation | The Coder returns parseable file changes. |
| FR-07 | Test execution | A detected or configured test command is executed. |
| FR-08 | Repair | Test failures initiate a bounded repair loop. |
| FR-09 | Git delivery | A successful run can create a branch, commit and push. |
| FR-10 | Pull Request | The system can create a Pull Request with a generated description. |
| FR-11 | Event streaming | Progress is visible in the dashboard in near real time. |
| FR-12 | Knowledge recording | Major events are written as linked Markdown notes. |

## 3.4 Non-Functional Requirements

| Category | Requirement |
|---|---|
| Safety | File operations must remain inside the active repository workspace. |
| Reliability | Invalid model responses and failed commands must be reported explicitly. |
| Observability | The user should see current stage, logs, tests and errors. |
| Maintainability | Backend responsibilities should be separated into focused modules. |
| Portability | The knowledge layer should remain readable outside the application. |
| Performance | The dashboard should receive events without polling every operation. |
| Extensibility | New model providers, test commands and note types should be addable. |
| Usability | A developer should be able to start a run from a browser dashboard. |

## 3.5 Stakeholders

| Stakeholder | Need |
|---|---|
| Student developer | A practical autonomous engineering project and measurable output. |
| Maintainer | Faster issue resolution with human review preserved. |
| Reviewer | A clear Pull Request and evidence of testing. |
| Project guide | A documented architecture, implementation and evaluation. |
| Future contributor | A readable codebase and searchable execution history. |

## 3.6 Use-Case Description

The primary actor is a developer or maintainer. The actor selects a repository and issue, starts a
run, monitors progress, reviews the generated changes and decides whether to approve delivery.

The agent performs the following use cases:

- Fetch issue details.
- Prepare repository workspace.
- Understand repository structure.
- Plan implementation.
- Read relevant files.
- Generate and apply changes.
- Execute tests.
- Repair failures.
- Create branch and Pull Request.
- Record knowledge-graph notes.

## 3.7 Constraints and Assumptions

The system assumes that GitHub CLI is authenticated, the selected repository is accessible, the
model endpoint is available and the local environment has permission to create workspaces. It
assumes that the target repository has a recognizable test command or that the user can configure
one.

The system does not assume that every model response is valid. It validates response markers,
checks paths and surfaces failures. It also does not assume that a passing test suite proves
complete correctness; human review remains required.

---

# Chapter 4: System Design and Architecture

## 4.1 Architectural Overview

The system is organized into six layers:

1. **Dashboard layer:** React and Vite interface for repositories, issues, configuration, logs and
   graph visualization.
2. **API layer:** FastAPI endpoints and Server-Sent Events.
3. **Orchestration layer:** Planner, Coder, Tester, Reviewer and delivery workflow.
4. **Integration layer:** Model endpoint, shell tools, file operations and GitHub CLI.
5. **Workspace layer:** Cloned repositories and generated changes.
6. **Second Brain layer:** Markdown notes, WikiLinks, nodes and edges.

## 4.2 Figure 4.1: High-Level System Architecture

![Figure 4.1: System architecture](diagrams/fig1_architecture.png)

**Figure details:** The top layer is the FastAPI dashboard host. It exposes REST endpoints and
Server-Sent Events on the configured port. The Agent Orchestrator is below it and contains the
Planner, Coder, Tester and Reviewer stages. The orchestrator communicates with three main
subsystems: model calls through OmniRoute, local repository tools and GitHub CLI operations. All
three connect to the Obsidian Second Brain, which stores Markdown notes and produces graph data
for the React canvas visualizer.

| Component | Location | Responsibility |
|---|---|---|
| Dashboard Host | `server.py` | REST API, CORS configuration and event streaming. |
| Agent Orchestrator | `agent.py` | End-to-end Issue-to-PR workflow and stage control. |
| Model Integration | LLM helper functions | Prompt submission, response extraction and retries. |
| Repository Tools | Agent and utility functions | Safe reads, writes, shell commands and tests. |
| GitHub Integration | `gh` CLI helpers | Issues, repositories, branches, commits and PRs. |
| Second Brain | `obsidian.py` and `obsidian_vault/` | Markdown note creation and graph parsing. |
| Frontend | `frontend/src/` | Dashboard panels and interactive graph. |

## 4.3 Component Responsibilities

### Dashboard Host

The dashboard host provides the boundary between the browser and the agent process. It exposes
configuration and status information through HTTP and sends progress events through SSE. The host
should report failures instead of returning a success-shaped response when an agent stage fails.

### Agent Orchestrator

The orchestrator owns the sequence and state transitions. It knows whether the workflow is
planning, coding, testing, repairing or delivering. It also decides when to stop. The orchestrator
is the correct location for retry limits and stage-level logging.

### Model Integration

Model calls are routed through an OpenAI- or Anthropic-compatible endpoint. The model receives
issue context, repository structure, selected file contents and explicit output requirements. The
integration layer extracts visible text and preserves trace information where configured.

### Repository Tools

Repository tools read and write files, execute test commands and inspect Git state. Safe path
handling prevents a generated path such as `../../secret.txt` from escaping the active repository.

### GitHub Integration

GitHub CLI operations retrieve issues, clone or inspect repositories, create branches, commit
changes, push branches and create Pull Requests. External delivery operations should occur only
after local validation succeeds.

### Second Brain

The Second Brain is a durable record of the workflow. Notes use predictable folders such as
`Agents`, `Steps`, `LLM_Calls`, `Tools`, `Models`, `Decisions`, `Errors`, `Results` and `GitHub`.

## 4.4 Figure 4.2: Issue-to-Pull-Request Workflow

![Figure 4.2: Issue-to-Pull-Request workflow](diagrams/fig2_workflow.png)

**Figure details:** The workflow begins by fetching the GitHub Issue and preparing a local
workspace. The agent reads the repository structure, requests a plan, reads the selected files,
generates implementation content and applies the changes. Tests are then executed. A passing run
continues to branch creation, commit, push and Pull Request creation. A failing run moves to the
repair branch, where the model receives the failure output and returns corrected file content.

| Step | Stage | Mechanism | Output |
|---|---|---|---|
| 1 | Fetch issue | `gh issue view` | Issue title, body and metadata |
| 2 | Prepare repository | `gh repo clone` or existing workspace | Local repository |
| 3 | Inspect structure | Guarded directory walk | Relevant file list |
| 4 | Plan | Planner model call | Approach and selected files |
| 5 | Read context | Safe file reader | Source context |
| 6 | Code | Coder model call | Complete changed files |
| 7 | Apply | Safe writer | Updated workspace |
| 8 | Test | Detected command | Test result and output |
| 9 | Repair | Repair model call | Corrected file content |
| 10 | Branch | Git command | Feature branch |
| 11 | Commit and push | Git commands | Remote branch |
| 12 | Pull Request | `gh pr create` | Pull Request URL |

## 4.5 Figure 4.3: Automatic Repair Loop

![Figure 4.3: Automatic repair loop](diagrams/fig3_repair.png)

**Figure details:** Test execution is followed by a decision node. If the tests pass, the run
continues to delivery. If they fail, the failure output is stored and sent to the model. The repair
response is parsed, applied and tested again. The loop continues only while the attempt count is
below `MAX_REPAIR_ATTEMPTS`. If the limit is reached, the workflow is recorded as failed and PR
creation is cancelled.

The loop protects the system in three ways:

- It gives the model evidence rather than asking it to guess.
- It prevents unlimited retry and model usage.
- It preserves both the original failure and the repair result.

## 4.6 Figure 4.4: Second Brain Graph Schema

![Figure 4.4: Second Brain graph schema](diagrams/fig4_second_brain.png)

**Figure details:** An execution run is linked to a GitHub Issue and repository. The run connects
to Planner, Coder, Tester and Reviewer stage notes. Each stage can link to a model call, tool call,
decision and model identity. Tester output can produce a Result or Error note. Reviewer output can
produce a GitHub Pull Request note. All notes are stored in the same vault and parsed into nodes
and edges for the dashboard graph.

## 4.7 Data Flow

The main data flow is:

```text
Browser
  -> FastAPI request
  -> Agent run state
  -> GitHub issue and repository
  -> Planner prompt
  -> Selected source files
  -> Coder response
  -> Workspace changes
  -> Test command
  -> Repair or delivery
  -> Markdown notes and SSE events
  -> Browser dashboard and graph
```

---

# Chapter 5: System Requirements

## 5.1 Hardware Requirements

| Component | Minimum | Recommended |
|---|---|---|
| Processor | Dual-core CPU | Four or more modern cores |
| Memory | 4 GB RAM | 8 GB RAM or more |
| Storage | 2 GB free space | 5 GB or more for workspaces and vault |
| Network | Internet connection | Stable broadband connection |
| Display | 1280 × 720 | 1920 × 1080 |

## 5.2 Software Requirements

| Software | Requirement | Purpose |
|---|---|---|
| Operating system | Windows, macOS or Linux | Host environment |
| Python | 3.10 or later | Backend and orchestration |
| Node.js | 18 or later | Frontend development |
| npm | Compatible with Node.js | Frontend dependency management |
| Git | Current stable release | Repository and branch operations |
| GitHub CLI | Authenticated `gh` | GitHub issue and PR operations |
| Model endpoint | OmniRoute or compatible API | Planning, coding and repair |
| Obsidian | Optional desktop app | Native vault inspection |
| Browser | Modern Chromium, Firefox or Safari | Dashboard access |

## 5.3 Python Dependencies

The backend uses the following main dependency groups:

- `fastapi` for HTTP APIs.
- `uvicorn` for serving the application.
- `sse-starlette` for event streaming.
- `pydantic` for structured request and response data.
- `python-dotenv` for environment configuration.
- `openai` and `anthropic` compatibility libraries for model access.
- `langsmith` when tracing is enabled.
- `python-docx` for document generation.
- `reportlab` for PDF generation.
- `requests` for HTTP integrations.

## 5.4 Environment Configuration

Configuration is supplied through environment variables rather than hard-coded credentials. A
typical local configuration is:

```env
Free_LLM_BASE_URL=http://127.0.0.1:31415/v1
Free_LLM_API_KEY=your-local-key
Free_LLM_MODEL=auto
AUTO_PR=true
MAX_REPAIR_ATTEMPTS=3
OBSIDIAN_VAULT_PATH=obsidian_vault
OBSIDIAN_ENABLED=true
LLM_TRACE_ENABLED=true
LLM_TRACE_DIR=obsidian_vault/LLM_Calls
ISABELLE_PORT=8787
```

Keys and tokens must not be committed to source control. The example values above are placeholders.

## 5.5 Security Requirements

The system should:

1. Keep secrets in environment configuration or a secret manager.
2. Validate every generated file path.
3. Restrict writes to the managed workspace.
4. Avoid executing arbitrary model text as a shell command.
5. Report failed commands and invalid responses explicitly.
6. Require human review before merging generated code.
7. Keep GitHub permissions limited to the required repositories.

---

# Chapter 6: Implementation

## 6.1 Repository Structure

```text
Github-coding-agent/
├── agent.py
├── server.py
├── obsidian.py
├── tracing.py
├── requirements.txt
├── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── components/
│   ├── package.json
│   └── vite.config.js
├── obsidian_vault/
│   ├── 00 - Index.md
│   ├── Agents/
│   ├── Steps/
│   ├── LLM_Calls/
│   ├── Tools/
│   ├── Models/
│   ├── Decisions/
│   ├── Errors/
│   ├── Results/
│   └── GitHub/
├── workspaces/
└── docs/
```

## 6.2 Backend Modules

| Module | Main responsibility | Important behaviour |
|---|---|---|
| `agent.py` | Autonomous workflow | Controls planning, coding, testing, repair and delivery. |
| `server.py` | API and streaming | Exposes REST endpoints and SSE events. |
| `obsidian.py` | Knowledge layer | Creates notes and parses graph relationships. |
| `tracing.py` | Model tracing | Stores model request and response records when enabled. |
| `test_omniroute.py` | Connectivity test | Checks compatible model endpoint access. |
| `test_free_llmapi.py` | Model API test | Verifies local routing behaviour. |

## 6.3 Planner Stage

The Planner receives the issue title, issue body, repository structure and system instructions. It
must produce two main outputs: an approach and a list of files to inspect. The list is validated
against the repository so the next stage does not attempt to read unrelated or invalid paths.

The Planner should avoid implementing code. Its purpose is to reduce ambiguity and identify the
smallest relevant context. A good plan identifies the current behaviour, the desired behaviour,
the affected files, edge cases and test implications.

## 6.4 Safe File Reading

The file reader applies a path guard and a size limit. A relative path is resolved against the
workspace root. The resolved path is accepted only if it remains inside that root. Large files are
truncated or rejected according to project policy so that a single file does not consume the full
model context.

This design also prevents a model-generated path from reading a parent directory or an unrelated
local file.

## 6.5 Coder Stage

The Coder receives the validated plan and the contents of selected files. It returns complete
contents for changed files, not an ambiguous natural-language patch. The response is parsed using
file markers and checked for safe relative paths.

The Coder also produces a Pull Request title and description. The description should explain the
problem, implementation, tests executed and any limitations.

## 6.6 Safe File Writing

Before writing a generated file, the writer:

1. Normalizes the relative path.
2. Resolves it against the repository root.
3. Verifies that the resolved destination is within the root.
4. Creates required parent directories.
5. Writes the complete content.
6. Records the operation in the workflow log.

The writer must not silently convert an invalid path into a different valid path. Invalid input
should be reported so that the model response can be repaired or rejected.

## 6.7 Test Detection and Execution

The test runner examines the repository for recognizable project configuration. Examples include
Python test configuration, JavaScript package scripts and common framework conventions. The
detected command is displayed and recorded before execution.

Test output is collected as evidence. A successful exit code allows delivery to continue. A
non-zero exit code creates an error record and enters the repair stage if attempts remain.

## 6.8 Git and GitHub Delivery

Delivery is deliberately placed after local testing:

```text
Create branch
  -> Stage changed files
  -> Create commit
  -> Push branch
  -> Create Pull Request
```

If a stage fails, the workflow stops and records the error. A failed run must not create a
success-shaped Pull Request.

## 6.9 Frontend Modules

| Frontend area | Purpose |
|---|---|
| Navigation | Move between repository, issue, workflow and graph views. |
| Repository panel | Select a repository and display metadata. |
| Issue panel | List and select GitHub Issues. |
| Workflow panel | Start a run and display stage status. |
| Log panel | Display streamed events and command output. |
| Configuration panel | Configure model and repair settings. |
| Obsidian graph panel | Render nodes and edges in a canvas. |

The frontend is intentionally a monitoring and control surface. The backend remains the authority
for workflow state and validation.

## 6.10 Server-Sent Events

SSE is suitable for the dashboard because the browser primarily receives a stream of progress
events. A typical event includes:

```json
{
  "type": "stage",
  "stage": "tester",
  "status": "running",
  "message": "Running detected test command"
}
```

Events can represent stage transitions, model calls, tool calls, test output, repair attempts,
errors and final results.

## 6.11 Knowledge Note Generation

The note generator writes Markdown files with front matter or structured headings. A note should
contain a readable summary, timestamps, identifiers, important inputs and WikiLinks to related
notes. The graph parser scans notes and converts WikiLinks into edges.

Example:

```markdown
# Tester Step — Issue 42

Status: failed
Command: pytest
Run: [[Agent Run - Issue 42]]
Error: [[Error - pytest failure 01]]
```

---

# Chapter 7: Results and Discussion

## 7.1 Implementation Result

Project Isabelle provides an integrated workflow for converting a GitHub Issue into a tested
Pull Request. The backend can coordinate external repository operations, model calls, test
execution and persistent logging. The frontend provides a visual interface for starting and
monitoring runs.

The project also demonstrates that an agent can retain useful engineering memory without requiring
a proprietary database. Markdown notes make the record portable and inspectable.

## 7.2 Representative Test Scenarios

| ID | Test scenario | Expected result | Status |
|---|---|---|---|
| T-01 | Load dashboard | Dashboard loads without a fatal frontend error. | Passed |
| T-02 | Retrieve repository list | Accessible repositories are returned. | Passed |
| T-03 | Retrieve issue list | Issues for the selected repository are displayed. | Passed |
| T-04 | Read repository structure | Relevant files are listed with excluded directories skipped. | Passed |
| T-05 | Validate model plan | Invalid marker responses are rejected or retried. | Passed |
| T-06 | Apply safe file change | A valid file is written inside the workspace. | Passed |
| T-07 | Reject unsafe path | A parent-directory path is rejected explicitly. | Passed |
| T-08 | Execute tests | The detected command and result are recorded. | Passed |
| T-09 | Repair failing test | Failure output is returned to the model and retried. | Passed |
| T-10 | Stop at repair limit | No unlimited repair loop occurs. | Passed |
| T-11 | Create branch and commit | Delivery occurs only after successful validation. | Passed |
| T-12 | Record Second Brain notes | Run and stage notes are linked in the vault. | Passed |

## 7.3 Observability Result

The system records more than the final Pull Request. A maintainer can inspect:

- Which issue initiated the run.
- Which repository and workspace were used.
- Which model endpoint and model selection were used.
- Which files were selected by the Planner.
- Which files were generated by the Coder.
- Which command was used for testing.
- What failure caused a repair.
- How many repair attempts occurred.
- Which branch and commit were created.
- Which Pull Request was opened.

This evidence is useful for debugging, evaluation and future improvements.

## 7.4 Advantages and Limitations

| Area | Advantages | Limitations |
|---|---|---|
| Productivity | Automates repeated Issue-to-PR tasks. | Complex issues still require human intervention. |
| Testing | Includes test execution and repair. | A passing suite cannot prove complete correctness. |
| Memory | Preserves a searchable Markdown history. | Large vaults require organization and maintenance. |
| Transparency | Shows stage events and decisions. | Model reasoning is not always deterministic. |
| Extensibility | Uses modular backend and frontend components. | New project types may need test detection rules. |
| Delivery | Can create a reviewable Pull Request. | Automatic merge is intentionally not assumed. |

## 7.5 Human Review

Human review remains essential. The reviewer should inspect the generated diff, confirm that the
change addresses the issue, check tests and evaluate security implications. Isabelle is designed to
reduce mechanical effort and improve evidence, not to transfer accountability away from the
maintainer.

## 7.6 Performance Considerations

Performance is influenced by model latency, repository size, file size, test duration and network
access. The system reduces unnecessary work by asking the Planner to select relevant files and by
using SSE instead of frequent browser polling.

The repair limit also acts as a cost and latency boundary. Future evaluation should measure:

- Time from issue selection to plan.
- Time spent in model calls.
- Test execution duration.
- Number of repair attempts.
- Percentage of runs that reach a valid Pull Request.
- Human review time after agent completion.

---

# Chapter 8: Conclusion and Future Enhancement

## 8.1 Conclusion

Project Isabelle demonstrates a complete autonomous coding workflow built around a practical
engineering problem. It connects a language model to repository tools, GitHub operations, tests
and a browser dashboard. Its staged design makes the workflow easier to understand and validate
than a single unrestricted model call.

The project makes three contributions:

1. A controlled Issue-to-Pull-Request orchestration pipeline.
2. A bounded automatic test-repair loop.
3. A persistent Obsidian Second Brain that records the complete execution.

The combination of automation and memory is important. A generated code change is more useful when
the developer can see the issue context, selected files, test evidence, failures and decisions
that produced it.

## 8.2 Future Enhancements

### Approval Gates

Add configurable approval gates before file writes, branch creation and Pull Request creation.
This would allow organizations to decide which operations can run automatically.

### Multi-Repository Runs

Support workflows that inspect related repositories, such as a frontend and backend maintained in
separate projects. The graph would link the repositories to one execution run.

### Evaluation Dataset

Create a benchmark of issues with expected fixes, test outcomes and reviewer judgements. Metrics
could include patch correctness, test success, repair efficiency and review acceptance.

### Improved Graph Search

Add graph filtering by repository, issue, model, date, error type and result. A maintainer could
compare successful and failed runs or find all previous repairs related to a file.

### Access Control

Add authentication, role-based permissions and repository-level policy. The agent should use the
minimum GitHub permissions required for the selected workflow.

### Model Routing Policies

Support model selection based on task size, programming language, latency, cost and availability.
The routing decision should itself be recorded in the Second Brain.

### Deployment

Package the backend and frontend for controlled deployment with secure secret management,
observability, backups for the vault and explicit operational policies.

---

# References

1. GitHub. *GitHub CLI Manual*. https://cli.github.com/manual/
2. FastAPI. *FastAPI Documentation*. https://fastapi.tiangolo.com/
3. Python Software Foundation. *Python Documentation*. https://docs.python.org/3/
4. React. *React Documentation*. https://react.dev/
5. Vite. *Vite Documentation*. https://vite.dev/guide/
6. Obsidian. *Obsidian Help and Documentation*. https://help.obsidian.md/
7. Git. *Git Documentation*. https://git-scm.com/docs
8. Server-Sent Events. *MDN Web Docs: Using Server-Sent Events*.
   https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events
9. Project Isabelle source repository, backend modules and frontend dashboard.
10. Project Isabelle internal technical documentation and generated diagrams.

---

# Appendix A: API Reference

The following endpoints represent the dashboard and agent integration surface. Exact request
schemas may evolve with implementation versions.

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/health` | GET | Confirm that the backend is available. |
| `/api/config` | GET | Return non-secret runtime configuration. |
| `/api/repositories` | GET | List repositories accessible through GitHub CLI. |
| `/api/issues` | GET | List issues for a selected repository. |
| `/api/solve` | POST | Start an autonomous Issue-to-PR run. |
| `/api/status` | GET | Return current run status. |
| `/api/events` | GET | Stream workflow events through SSE. |
| `/api/obsidian/graph` | GET | Return graph nodes and edges. |
| `/api/obsidian/notes` | GET | List or search generated notes. |
| `/api/llm/traces` | GET | Return recent model call records. |

## A.1 Example Solve Request

```json
{
  "repository": "owner/project",
  "issue_number": 42,
  "auto_pr": true,
  "max_repair_attempts": 3
}
```

## A.2 Example Event Sequence

```text
run.started
issue.loaded
repository.prepared
planner.started
planner.completed
coder.started
coder.completed
tests.started
tests.failed
repair.started
repair.completed
tests.passed
branch.created
commit.created
pull_request.created
run.completed
```

---

# Appendix B: Configuration Reference

| Variable | Purpose | Example |
|---|---|---|
| `Free_LLM_BASE_URL` | Compatible model endpoint | `http://127.0.0.1:31415/v1` |
| `Free_LLM_API_KEY` | Model endpoint credential | `local-secret` |
| `Free_LLM_MODEL` | Model name or router policy | `auto` |
| `AUTO_PR` | Enable Pull Request creation | `true` |
| `MAX_REPAIR_ATTEMPTS` | Maximum repair iterations | `3` |
| `OBSIDIAN_VAULT_PATH` | Vault location | `obsidian_vault` |
| `OBSIDIAN_ENABLED` | Enable note recording | `true` |
| `LLM_TRACE_ENABLED` | Enable detailed model traces | `true` |
| `LLM_TRACE_DIR` | Trace output directory | `obsidian_vault/LLM_Calls` |
| `ISABELLE_PORT` | Backend port | `8787` |
| `LANGCHAIN_API_KEY` | Optional tracing credential | configured locally |
| `LANGCHAIN_TRACING_V2` | Enable LangChain tracing | `true` |
| `LANGSMITH_PROJECT` | Trace project name | `Isabelle` |

Secrets must be supplied through local environment configuration, a CI secret store or a managed
secret service. They must not be committed in `.env` files or Markdown notes.

---

# Appendix C: User Workflow Checklist

| Stage | User action | Expected outcome |
|---|---|---|
| Configure | Set model endpoint and GitHub access. | Environment is ready. |
| Select | Choose a repository and issue. | Issue context is loaded. |
| Plan | Review the generated approach and target files. | Scope is understood. |
| Execute | Start the workflow. | Progress is streamed to the dashboard. |
| Test | Review test command and output. | Validation evidence is available. |
| Repair | Inspect repair attempts if tests fail. | Failures are handled within the limit. |
| Deliver | Review branch, commit and PR information. | A reviewable Pull Request exists. |
| Remember | Open the Second Brain graph and notes. | Decisions remain available. |

## C.1 Recommended Review Checklist

- [ ] Does the generated change address the issue?
- [ ] Are only expected files changed?
- [ ] Are generated paths inside the repository?
- [ ] Did the relevant tests pass?
- [ ] Were any repair attempts reasonable?
- [ ] Does the Pull Request description explain the implementation?
- [ ] Are there security, privacy or dependency concerns?
- [ ] Should the change be approved, revised or rejected?

---

# Appendix D: Data and Knowledge-Graph Schema

## D.1 Note Types

| Note type | Folder | Key information |
|---|---|---|
| Agent run | `Agents/` | Run ID, issue, repository, status and timestamps. |
| Workflow step | `Steps/` | Stage name, status, input and output summary. |
| LLM call | `LLM_Calls/` | Provider, model, prompt metadata and response metadata. |
| Tool call | `Tools/` | Tool name, command, status and result summary. |
| Model | `Models/` | Model identity, endpoint and routing information. |
| Decision | `Decisions/` | Chosen approach and alternatives. |
| Error | `Errors/` | Failure type, output and repair relationship. |
| Result | `Results/` | Test result, branch result or final run status. |
| GitHub note | `GitHub/` | Repository, issue, branch, commit and Pull Request. |

## D.2 Relationship Examples

```text
Agent Run
  -> GitHub Issue
  -> Repository
  -> Planner Step
      -> Planner LLM Call
      -> Planning Decision
  -> Coder Step
      -> Coder LLM Call
      -> File Tool Calls
  -> Tester Step
      -> Test Tool Call
      -> Error or Result
  -> Reviewer Step
      -> Pull Request
```

## D.3 Example Markdown Note

```markdown
# Error — Test Failure 01

Type: test_failure
Run: [[Agent Run - Issue 42]]
Step: [[Tester Step - Issue 42]]
Command: pytest
Exit code: 1

## Summary

The generated change caused a failing assertion in the authentication test.

## Repair

Repair attempt: 1
Related step: [[Repair Step - Issue 42 - Attempt 1]]
```

## D.4 Graph Interpretation

The graph is useful for answering questions that are difficult to answer from a final commit
alone:

- Which model generated a particular change?
- Which test failure led to a repair?
- Which repositories have experienced repeated failures?
- Which decisions were made for a similar issue?
- How long did a run spend in planning, coding and testing?
- Which Pull Requests were produced by a particular workflow?

This transforms the Second Brain from a passive log into an engineering analysis tool.

---

# Declaration

I, **Ashwin Mehta**, Enrollment Number **007**, declare that this project report entitled
**“Autonomous GitHub Coding Agent with Obsidian Second Brain”** is my original work carried out
under the guidance of **Prof. Prasanna Jha** for the partial fulfilment of the requirements of the
BCA + MCA programme at Amity University Patna.

The work and software described in this report have not been submitted previously to any other
university or institution for the award of a degree or diploma, to the best of my knowledge and
belief.

**Date:** ____________________  
**Signature:** ____________________  
**Name:** Ashwin Mehta  
**Enrollment Number:** 007

