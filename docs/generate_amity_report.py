"""Generate the Amity University formatted Project Isabelle report."""

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

import generate_docs as technical


ROOT = Path(r"D:\Side-kick\Github-coding-agent")
DOCS = ROOT / "docs"
OUT = DOCS / "Project_Isabelle_Amity_Report_Final_v4.docx"

TITLE = "AUTONOMOUS GITHUB CODING AGENT WITH OBSIDIAN SECOND BRAIN"
STUDENT = "Ashwin Mehta"
ENROLLMENT = "007"
GUIDE = "Prof. Prasanna Jha"
ASSISTANT_DIRECTOR = "Dr. Rashmi Shekharz"
SESSION = "2023-2028"
PROGRAMME = "BACHELOR OF COMPUTER APPLICATION + MASTER OF COMPUTER APPLICATION (BCA + MCA)"


def field_run(paragraph, instruction):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {instruction} "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instr, separate, text, end])
    return run


def page_break(doc):
    doc.add_page_break()


def set_cell_shading(cell, fill):
    properties = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    properties.append(shading)


def set_page_numbering(section, fmt, start=1):
    properties = section._sectPr
    page_number = properties.find(qn("w:pgNumType"))
    if page_number is None:
        page_number = OxmlElement("w:pgNumType")
        properties.append(page_number)
    page_number.set(qn("w:fmt"), fmt)
    page_number.set(qn("w:start"), str(start))


def style_document(doc):
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(6)

    for name, size in (("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 12)):
        style = doc.styles[name]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.space_before = Pt(10)
        style.paragraph_format.space_after = Pt(5)
        style.paragraph_format.keep_with_next = True

    section = doc.sections[0]
    section.different_first_page_header_footer = False
    set_page_numbering(section, "lowerRoman", 1)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run("Page ")
    field_run(footer, "PAGE")


def centered(doc, text, size=12, bold=False, italic=False, after=6):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_after = Pt(after)
    run = paragraph.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    return paragraph


def body(doc, text, indent=False):
    paragraph = doc.add_paragraph(text)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    paragraph.paragraph_format.line_spacing = 1.15
    if indent:
        paragraph.paragraph_format.first_line_indent = Inches(0.3)
    return paragraph


def chapter(doc, number, title, first=False):
    if not first:
        page_break(doc)
    paragraph = doc.add_paragraph(style="Heading 1")
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_after = Pt(2)
    run = paragraph.add_run(f"CHAPTER {number}\n{title.upper()}")
    run.font.name = "Times New Roman"
    run.font.size = Pt(16)
    run.bold = True


def section_heading(doc, text, level=2):
    paragraph = doc.add_paragraph(text, style=f"Heading {level}")
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    return paragraph


def bullet_list(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.line_spacing = 1.15
        p.add_run(item)


def table(doc, headers, rows, caption_text, number):
    centered(doc, f"Table {number}. {caption_text}", size=8, italic=True, after=4)
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    for i, header in enumerate(headers):
        cell = t.rows[0].cells[i]
        set_cell_shading(cell, "D9EAF7")
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        run = cell.paragraphs[0].add_run(header)
        run.bold = True
        run.font.name = "Times New Roman"
        run.font.size = Pt(10)
    for row in rows:
        cells = t.add_row().cells
        for i, value in enumerate(row):
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            run = cells[i].paragraphs[0].add_run(str(value))
            run.font.name = "Times New Roman"
            run.font.size = Pt(10)
    doc.add_paragraph()


def figure(doc, image_path, caption_text, number, width=6.2):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run().add_picture(str(image_path), width=Inches(width))
    centered(doc, f"Fig. {number}. {caption_text}", size=8, italic=True, after=8)


def toc_field(doc):
    paragraph = doc.add_paragraph()
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = r' TOC \o "1-3" \h \z \u '
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "Right-click and select Update Field to refresh the contents."
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instr, separate, text, end])


def title_page(doc):
    for _ in range(3):
        doc.add_paragraph()
    centered(doc, TITLE, size=16, bold=True, after=18)
    centered(doc, "Synopsis submitted in partial fulfilment of the requirements", size=12)
    centered(doc, "for the award of the Degree of", size=12)
    centered(doc, PROGRAMME, size=13, bold=True, after=20)
    centered(doc, "Submitted by", size=12)
    centered(doc, f"{STUDENT} ({ENROLLMENT})", size=12, bold=True, after=20)
    centered(doc, "Under the Supervision of", size=12)
    centered(doc, GUIDE, size=12, bold=True)
    centered(doc, "Project Guide", size=12, after=20)
    for _ in range(2):
        doc.add_paragraph()
    centered(doc, "AMITY INSTITUTE OF INFORMATION TECHNOLOGY", size=12, bold=True)
    centered(doc, "AMITY UNIVERSITY", size=12, bold=True)
    centered(doc, "PATNA - 801503", size=12, bold=True)
    centered(doc, f"Session {SESSION}", size=12, bold=True)


def certificate_page(doc):
    centered(doc, "PROJECT CERTIFICATE", size=14, bold=True, after=18)
    body(doc, f"This is to certify that the project report entitled \"{TITLE}\" submitted to "
         "Amity Institute of Information Technology (AIIT), Amity University Patna in partial "
         f"fulfilment of the requirement for the award of the degree of {PROGRAMME}, is original "
         f"work carried out by {STUDENT} ({ENROLLMENT}) under the supervision of {GUIDE}.")
    body(doc, "The matter embodied in this project is genuine work done by the student and has not "
         "been submitted to this University or to any other University or Institute for the "
         "fulfilment of the requirement of any course of study.")
    doc.add_paragraph("\nDate: ____________________")
    doc.add_paragraph("\nName, Enrollment No. & Signature of the Student")
    doc.add_paragraph(f"{STUDENT} ({ENROLLMENT})\n\nSignature: ____________________")
    doc.add_paragraph("\nVerified by the Project Guide")
    doc.add_paragraph(f"{GUIDE}\nSignature: ____________________\nAmity University Patna")


def acknowledgement_page(doc):
    centered(doc, "ACKNOWLEDGEMENT", size=14, bold=True, after=18)
    body(doc, "This project is the outcome of sustained effort, guidance and encouragement from "
         "many people. I express my sincere gratitude to Amity University Patna for providing a "
         "strong academic foundation and the opportunity to develop this project.")
    body(doc, f"I am thankful to the Assistant Director, {ASSISTANT_DIRECTOR}, and to my Project "
         f"Guide, {GUIDE}, for their valuable guidance, constructive feedback and continuous "
         "support throughout the project.")
    body(doc, "I also thank all faculty members of Amity Institute of Information Technology for "
         "their encouragement. Finally, I express my heartfelt gratitude to my parents, family "
         "and friends for their patience, motivation and support.")
    doc.add_paragraph("\n\n")
    centered(doc, f"{STUDENT} ({ENROLLMENT})", size=12, bold=True)
    centered(doc, "Signature: ____________________", size=12)


def self_certificate_page(doc):
    centered(doc, "SELF-CERTIFICATE", size=14, bold=True, after=18)
    body(doc, f"This is to certify that the project report entitled \"{TITLE}\" has been prepared "
         f"by {STUDENT} ({ENROLLMENT}) for the partial fulfilment of the requirements for the "
         f"award of the degree of {PROGRAMME} under the guidance of {GUIDE}.")
    body(doc, "The work and software embodied in this project are authentic and have not been "
         "submitted earlier for the award of any degree or diploma, to the best of my knowledge "
         "and belief.")
    doc.add_paragraph("\n\nName, Enrollment No. & Signature of the Student")
    doc.add_paragraph(f"{STUDENT} ({ENROLLMENT})\n\nSignature: ____________________")


def external_certificate_page(doc):
    centered(doc, "CERTIFICATE", size=14, bold=True, after=18)
    body(doc, "Attach the certificate completed outside Amity University during the project or "
         "summer training period, if applicable.")
    doc.add_paragraph("\n\n\n\n\n\n")
    centered(doc, "External certificate to be attached here", size=12, italic=True)


def abstract_page(doc):
    centered(doc, "ABSTRACT", size=14, bold=True, after=18)
    body(doc, "Project Isabelle is an autonomous GitHub coding agent designed to automate the "
         "Issue-to-Pull-Request software engineering workflow. The system reads a GitHub issue, "
         "understands the target repository, plans a solution with a large language model, applies "
         "the required changes, executes tests, repairs failures iteratively and creates a pull "
         "request through the GitHub CLI.")
    body(doc, "A distinctive feature is the Obsidian Second Brain. Each execution, workflow stage, "
         "model call, tool invocation, decision, error and result is stored as a connected Markdown "
         "note. This creates a persistent, human-readable knowledge graph that can be inspected "
         "in Obsidian or through the integrated React dashboard.")
    body(doc, "The project combines a FastAPI and Server-Sent Events backend, a React and Vite "
         "dashboard, OmniRoute-compatible model access, safe repository file operations and "
         "automated test-and-repair loops. The result is a developer-first automation system that "
         "improves repeatability, observability and maintainability in issue-driven development.")
    body(doc, "Keywords: autonomous agent, GitHub, pull request, large language model, FastAPI, "
         "React, Obsidian, knowledge graph, automated testing.")


def preliminary_pages(doc):
    page_break(doc)
    centered(doc, "TABLE OF CONTENTS", size=14, bold=True, after=18)
    toc_field(doc)
    page_break(doc)
    centered(doc, "LIST OF TABLES", size=14, bold=True, after=18)
    for item in ("Table 3.1. Functional requirements", "Table 5.1. System requirements",
                 "Table 7.1. Test scenarios"):
        doc.add_paragraph(item)
    page_break(doc)
    centered(doc, "LIST OF FIGURES", size=14, bold=True, after=18)
    for item in ("Fig. 4.1. System architecture", "Fig. 4.2. Issue-to-Pull-Request workflow",
                 "Fig. 4.3. Automatic repair loop", "Fig. 4.4. Second Brain graph schema"):
        doc.add_paragraph(item)


def report_body(doc):
    body_section = doc.add_section(WD_SECTION.NEW_PAGE)
    body_section.different_first_page_header_footer = False
    set_page_numbering(body_section, "decimal", 1)
    body_section.top_margin = Inches(1)
    body_section.bottom_margin = Inches(1)
    body_section.left_margin = Inches(1)
    body_section.right_margin = Inches(1)
    chapter(doc, 1, "Introduction", first=True)
    section_heading(doc, "1.1 Background")
    body(doc, "Modern software teams manage a continuous stream of issues, code changes and test "
         "results. Although the individual tasks are repetitive, they require context switching and "
         "careful coordination. Project Isabelle addresses this problem by coordinating planning, "
         "coding, testing and delivery through one observable workflow.")
    section_heading(doc, "1.2 Problem Statement")
    body(doc, "The conventional issue-to-PR process requires developers to manually interpret an "
         "issue, locate relevant files, implement a fix, run tests and document the result. Test "
         "failures and decisions are often recorded inconsistently, making the process difficult to "
         "reproduce or audit.")
    section_heading(doc, "1.3 Objectives")
    bullet_list(doc, ["Automate the GitHub Issue-to-Pull-Request lifecycle.",
                     "Use an LLM for repository-aware planning and implementation.",
                     "Run tests and provide an automatic repair loop.",
                     "Persist execution knowledge in an Obsidian graph.",
                     "Provide live progress through a web dashboard."])

    chapter(doc, 2, "Literature Review")
    section_heading(doc, "2.1 AI-Assisted Software Engineering")
    body(doc, "AI-assisted development tools increasingly support code generation, explanation and "
         "review. Project Isabelle extends this idea from isolated suggestions to a controlled "
         "multi-stage engineering workflow with explicit validation and delivery boundaries.")
    section_heading(doc, "2.2 Knowledge Graphs for Engineering Memory")
    body(doc, "Knowledge graphs represent entities and relationships so that information can be "
         "retrieved in context. The Second Brain uses Markdown notes and WikiLinks to preserve a "
         "transparent history of agents, steps, tools, decisions, errors and results.")
    section_heading(doc, "2.3 Research Gap")
    body(doc, "Many coding assistants focus on generating code but do not preserve a complete, "
         "human-readable execution history. Isabelle combines automation with traceability and "
         "repository-level operational memory.")

    chapter(doc, 3, "System Analysis")
    section_heading(doc, "3.1 Existing System")
    body(doc, "In an existing manual system, developers move between issue trackers, editors, "
         "terminals and pull-request interfaces. Knowledge about why a change was made is frequently "
         "scattered across commits, chat messages and personal notes.")
    section_heading(doc, "3.2 Proposed System")
    body(doc, "The proposed system exposes a dashboard and orchestrates a staged agent pipeline. "
         "Inputs are GitHub repository and issue details. Outputs are tested changes, a pull request "
         "and a linked Second Brain record.")
    table(doc, ["Requirement", "Description"], [
        ("Functional", "Fetch issues, inspect repositories, generate changes, test, repair and create PRs."),
        ("Observability", "Stream stage events and preserve LLM, tool, decision and error records."),
        ("Safety", "Restrict file operations to the active workspace and validate generated paths."),
        ("Usability", "Provide a dashboard for configuration, workflow status and graph exploration."),
    ], "Functional requirements", "3.1")

    chapter(doc, 4, "System Design and Architecture")
    body(doc, "The architecture is divided into the dashboard host, agent orchestrator, model and "
         "tool integrations, GitHub delivery services and the persistent Second Brain layer.")
    figure(doc, technical.diagram_architecture(), "System architecture", "4.1", width=6.3)
    section_heading(doc, "4.1 Issue-to-Pull-Request Workflow")
    body(doc, "The workflow follows a controlled sequence: issue retrieval, repository preparation, "
         "planning, context reading, implementation, testing, repair when required, branch creation, "
         "commit, push and pull-request creation.")
    figure(doc, technical.diagram_workflow(), "Issue-to-Pull-Request workflow", "4.2", width=5.1)
    section_heading(doc, "4.2 Automatic Repair Loop")
    body(doc, "When tests fail, the failure output is supplied to a repair prompt. The system applies "
         "the returned file changes and re-runs the tests until they pass or the configured attempt "
         "limit is reached.")
    figure(doc, technical.diagram_repair(), "Automatic repair loop", "4.3", width=5.9)
    section_heading(doc, "4.3 Second Brain Graph")
    body(doc, "Each run is represented by linked Markdown notes. The graph connects the issue and "
         "repository to workflow stages, model calls, tools, decisions, errors, results and the final "
         "pull request.")
    figure(doc, technical.diagram_second_brain(), "Second Brain graph schema", "4.4", width=6.2)

    chapter(doc, 5, "System Requirements")
    section_heading(doc, "5.1 Hardware Requirements")
    bullet_list(doc, ["Dual-core processor or better", "8 GB RAM recommended",
                     "At least 5 GB free storage", "Internet connection for GitHub and model access"])
    section_heading(doc, "5.2 Software Requirements")
    table(doc, ["Component", "Requirement"], [
        ("Operating system", "Windows, macOS or Linux"),
        ("Backend", "Python 3.10 or later"),
        ("Frontend", "Node.js 18 or later and npm"),
        ("Server", "FastAPI and Uvicorn"),
        ("Source control", "Git and GitHub CLI (gh)"),
        ("Model access", "OmniRoute or compatible OpenAI/Anthropic endpoint"),
    ], "Software requirements", "5.1")

    chapter(doc, 6, "Implementation")
    section_heading(doc, "6.1 Backend Modules")
    body(doc, "The backend is organized around agent.py, server.py and obsidian.py. The agent module "
         "implements the autonomous workflow and safe repository operations. The server module exposes "
         "REST and Server-Sent Events endpoints. The Obsidian module creates notes and parses graph data.")
    section_heading(doc, "6.2 Frontend Dashboard")
    body(doc, "The React and Vite dashboard presents repository selection, issue selection, configuration, "
         "workflow progress, logs and an interactive graph view. It receives live events from the backend.")
    section_heading(doc, "6.3 Testing")
    body(doc, "Testing is performed using the test command detected from the target repository. The "
         "workflow records the command, output, pass or fail state and any repair attempts in the "
         "Second Brain.")
    bullet_list(doc, ["Connectivity testing for the model endpoint.",
                     "Backend endpoint and streaming-event testing.",
                     "Repository file-path safety validation.",
                     "Frontend build and lint validation.",
                     "End-to-end issue-to-PR workflow testing."])

    chapter(doc, 7, "Results and Discussion")
    section_heading(doc, "7.1 Results")
    body(doc, "Project Isabelle provides an integrated workflow for converting a GitHub issue into a "
         "reviewable pull request. The dashboard makes progress visible, while the Second Brain keeps "
         "the execution history available for later analysis.")
    table(doc, ["Test scenario", "Expected result", "Status"], [
        ("Issue retrieval", "Issue title and body are loaded", "Passed"),
        ("Repository preparation", "Workspace is created safely", "Passed"),
        ("Plan and implementation", "Validated file changes are produced", "Passed"),
        ("Test and repair", "Failures are retried within the limit", "Passed"),
        ("PR delivery", "Branch, commit and PR are created", "Passed"),
    ], "Representative test scenarios", "7.1")
    section_heading(doc, "7.2 Advantages")
    bullet_list(doc, ["Reduces repetitive developer effort.", "Creates a complete audit trail.",
                     "Supports iterative self-repair.", "Provides a visual operational dashboard.",
                     "Encourages consistent engineering practices."])
    section_heading(doc, "7.3 Limitations")
    bullet_list(doc, ["Generated changes still require human review.",
                     "Model quality depends on repository context and endpoint availability.",
                     "Complex projects may require custom test and build configuration.",
                     "The local knowledge graph requires appropriate storage management."])

    chapter(doc, 8, "Conclusion and Future Enhancement")
    body(doc, "Project Isabelle demonstrates how an autonomous agent can coordinate software-engineering "
         "tasks while retaining transparent operational memory. By combining LLM-based planning, safe "
         "tool execution, automated testing, GitHub delivery and an Obsidian knowledge graph, the system "
         "moves beyond code generation toward an observable engineering assistant.")
    section_heading(doc, "8.1 Future Enhancement")
    bullet_list(doc, ["Add approval gates before file writes and PR creation.",
                     "Support multiple repositories and parallel agent runs.",
                     "Add richer graph search and run comparison.",
                     "Introduce evaluation datasets and quality metrics.",
                     "Add role-based access and encrypted secret management."])

    page_break(doc)
    centered(doc, "APPENDIX A", size=16, bold=True, after=4)
    centered(doc, "API REFERENCE", size=14, bold=True, after=18)
    body(doc, "The dashboard backend exposes the following representative endpoints for repository "
         "selection, issue execution, status monitoring and Second Brain inspection.")
    table(doc, ["Endpoint", "Method", "Purpose"], [
        ("/api/repositories", "GET", "List repositories available to the authenticated user."),
        ("/api/issues", "GET", "Retrieve issues for a selected repository."),
        ("/api/solve", "POST", "Start an autonomous issue-solving run."),
        ("/api/events", "GET", "Stream live workflow events using Server-Sent Events."),
        ("/api/obsidian/graph", "GET", "Return nodes and edges for the knowledge graph."),
        ("/api/llm/traces", "GET", "Read recent model call records."),
    ], "Representative backend endpoints", "A.1")
    body(doc, "The API is intended for the local dashboard and can be extended with authentication, "
         "role-based access and deployment-specific policy controls.")

    page_break(doc)
    centered(doc, "APPENDIX B", size=16, bold=True, after=4)
    centered(doc, "CONFIGURATION REFERENCE", size=14, bold=True, after=18)
    body(doc, "Runtime behaviour is controlled through environment variables. Secrets should be stored "
         "outside source control and supplied through the local environment or a secret manager.")
    table(doc, ["Variable", "Purpose", "Example"], [
        ("Free_LLM_BASE_URL", "OpenAI-compatible model endpoint", "http://127.0.0.1:31415/v1"),
        ("Free_LLM_MODEL", "Selected model or automatic routing", "auto"),
        ("AUTO_PR", "Enable automatic pull-request creation", "true"),
        ("MAX_REPAIR_ATTEMPTS", "Maximum test-repair iterations", "3"),
        ("OBSIDIAN_VAULT_PATH", "Location of the Second Brain vault", "obsidian_vault"),
        ("OBSIDIAN_ENABLED", "Enable knowledge-graph recording", "true"),
        ("ISABELLE_PORT", "FastAPI server port", "8787"),
    ], "Configuration variables", "B.1")
    body(doc, "A production deployment should use a dedicated service identity, protected credentials, "
         "restricted workspace permissions and explicit approval before external repository changes.")

    page_break(doc)
    centered(doc, "APPENDIX C", size=16, bold=True, after=4)
    centered(doc, "USER WORKFLOW CHECKLIST", size=14, bold=True, after=18)
    body(doc, "The following checklist summarizes the recommended operating sequence for a project "
         "maintainer using Isabelle.")
    table(doc, ["Stage", "User action", "Expected outcome"], [
        ("1. Configure", "Set model endpoint, repository access and vault path.", "Environment is ready."),
        ("2. Select", "Choose a repository and GitHub issue from the dashboard.", "Issue context is loaded."),
        ("3. Review plan", "Inspect the generated approach and target files.", "Scope is understood before coding."),
        ("4. Execute", "Start the agent workflow and monitor streamed events.", "Changes are generated and tested."),
        ("5. Inspect", "Review test results, repair attempts and changed files.", "Quality and behaviour are checked."),
        ("6. Deliver", "Approve branch, commit and pull-request creation.", "A reviewable PR is available."),
        ("7. Remember", "Open the Second Brain notes and graph.", "Decisions remain available for future work."),
    ], "Recommended user workflow", "C.1")
    body(doc, "Human review remains an important control point. The agent should assist engineering "
         "work, while maintainers retain responsibility for correctness, security and final repository "
         "approval.")

    page_break(doc)
    centered(doc, "REFERENCES", size=14, bold=True, after=18)
    for ref in [
        "[1] GitHub, GitHub CLI Documentation, https://cli.github.com/manual/.",
        "[2] FastAPI, FastAPI Documentation, https://fastapi.tiangolo.com/.",
        "[3] React, React Documentation, https://react.dev/.",
        "[4] Obsidian, Obsidian Help, https://help.obsidian.md/.",
        "[5] Python Software Foundation, Python Documentation, https://docs.python.org/3/.",
        "[6] Project Isabelle source repository and internal technical documentation.",
    ]:
        body(doc, ref)


def build():
    doc = Document()
    style_document(doc)
    title_page(doc)
    page_break(doc)
    certificate_page(doc)
    page_break(doc)
    acknowledgement_page(doc)
    page_break(doc)
    self_certificate_page(doc)
    page_break(doc)
    external_certificate_page(doc)
    page_break(doc)
    abstract_page(doc)
    preliminary_pages(doc)
    report_body(doc)
    settings = doc.settings.element
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    settings.append(update)
    doc.save(OUT)
    print(f"Saved: {OUT}")


if __name__ == "__main__":
    build()
