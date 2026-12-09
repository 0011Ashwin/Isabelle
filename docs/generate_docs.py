"""
Generate professional Word (.docx) technical documentation for Project Isabelle
(Side-Kick Agent) — Autonomous GitHub Coding Agent with an Obsidian Second Brain.

Author: Ashwin Mehta
GitHub: https://github.com/0011Ashwin

Produces:
  docs/diagrams/*.png          (flow diagrams, rendered with matplotlib)
  docs/Project_Isabelle_Technical_Documentation.docx
"""

import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon
import numpy as np

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ---------------------------------------------------------------------------
# PATHS
# ---------------------------------------------------------------------------
BASE = Path(r"D:\side-kick\Github-coding-agent")
DOCS = BASE / "docs"
DIA = DOCS / "diagrams"
DIA.mkdir(parents=True, exist_ok=True)

OUT_DOCX = DOCS / "Project_Isabelle_Technical_Documentation.docx"

# ---------------------------------------------------------------------------
# PALETTE
# ---------------------------------------------------------------------------
NAVY   = "#1F4E79"
BLUE   = "#2E74B5"
LIGHT  = "#DEEBF7"
GREEN  = "#548235"
GRN_LT = "#E2EFDA"
RED    = "#C00000"
RED_LT = "#FBE5E5"
ORANGE = "#BF9000"
ORG_LT = "#FFF2CC"
PURPLE = "#7030A0"
GRAY   = "#7F7F7F"
LIGHTGRAY = "#F5F5F5"

# ---------------------------------------------------------------------------
# DIAGRAM HELPERS
# ---------------------------------------------------------------------------
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["font.size"] = 10


def box(ax, cx, cy, w, h, text, fc=LIGHT, ec=BLUE, fs=10, weight="normal",
        tc=NAVY, ls="-", lw=1.4):
    p = FancyBboxPatch((cx - w / 2.0, cy - h / 2.0), w, h,
                       boxstyle="round,pad=0.015,rounding_size=0.05",
                       fc=fc, ec=ec, lw=lw, linestyle=ls)
    ax.add_patch(p)
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs,
            fontweight=weight, color=tc)


def diamond(ax, cx, cy, w, h, text, fs=9):
    pts = [(cx, cy + h / 2.0), (cx + w / 2.0, cy), (cx, cy - h / 2.0),
           (cx - w / 2.0, cy)]
    ax.add_patch(Polygon(pts, closed=True, fc=ORG_LT, ec=ORANGE, lw=1.4))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs,
            color=ORANGE, fontweight="bold")


def arrow(ax, p1, p2, text=None, color=BLUE, lw=1.8, label_fs=8.5,
          label_dx=0.0, label_dy=0.0, rad=0.0, above=True):
    ax.annotate("", xy=p2, xytext=p1,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                connectionstyle=f"arc3,rad={rad}",
                                shrinkA=3, shrinkB=3))
    if text:
        mx, my = (p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0
        ax.text(mx + label_dx, my + label_dy, text, fontsize=label_fs,
                ha="center", va="center", color=color, fontweight="bold")


def new_fig(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.set_axis_off()
    fig.patch.set_facecolor("white")
    return fig, ax


def save(fig, name):
    path = DIA / name
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


# --- Figure 1: System Architecture -----------------------------------------
def diagram_architecture():
    fig, ax = new_fig(11.5, 6.4)
    ax.set_ylim(0, 8)

    box(ax, 6.0, 7.25, 10.4, 1.05,
        "GitHub Coding Agent  —  Dashboard Host\n"
        "FastAPI  •  server.py  •  REST + Server-Sent Events (port 8787)",
        fs=11, weight="bold")

    box(ax, 6.0, 5.55, 10.4, 1.15,
        "Agent Orchestrator  —  agent.py\n"
        "Planner   →   Coder   →   Tester   →   Reviewer",
        fs=11, weight="bold")

    # fan-out: orchestrator -> three subsystems
    for sx in (2.0, 6.0, 10.0):
        arrow(ax, (sx + (6 - 9) * 0.25, 4.92), (sx, 3.95))

    box(ax, 2.0, 3.15, 3.35, 1.15,
        "LLM Calls\nOmniRoute (Anthropic SDK)\n"
        "auto/best-free  •  thinking-tolerant", fs=9.5)
    box(ax, 6.0, 3.15, 3.35, 1.15,
        "Tool Calls — Repo Operations\n"
        "file I/O  •  shell  •  git  •  tests", fs=9.5)
    box(ax, 10.0, 3.15, 3.35, 1.15,
        "GitHub — gh CLI\nissues  •  branch  •  PR  •  merge", fs=9.5)

    for sx in (2.0, 6.0, 10.0):
        arrow(ax, (sx, 2.57), (6.0, 1.95) if sx > 6 else (sx if sx < 6 else 6.0, 1.95))

    box(ax, 6.0, 1.15, 10.0, 0.95,
        "Second Brain Layer  —  Obsidian Vault  (obsidian.py)\n"
        "Persistent Markdown knowledge graph  •  WikiLinks  [[  ]]",
        fs=10, weight="bold", fc="white", ls="--")

    arrow(ax, (6.0, 0.68), (6.0, 0.30))
    ax.text(6.02, 0.05, "Graph View  —  Interactive HTML5 Canvas (React frontend)",
            ha="center", va="center", fontsize=9, color=GRAY)
    return save(fig, "fig1_architecture.png")


# --- Figure 2: Autonomous Issue -> PR workflow ------------------------------
def diagram_workflow():
    fig, ax = plt.subplots(figsize=(9.5, 13.5))
    ax.set_axis_off()
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 13)
    fig.patch.set_facecolor("white")

    CX = 3.0
    W = 5.6
    H = 0.75
    YS = [12.15, 11.3, 10.45, 9.6, 8.75, 7.9, 7.05, 6.2]

    steps = [
        "1. Fetch GitHub Issue\n(gh issue view)",
        "2. Clone / Locate Repository\n(workspaces/<repo>)",
        "3. Read Repository Structure\n(guard rails: skip build & vendor dirs)",
        "4. Plan Solution  —  OmniRoute LLM\n(approach + target files)",
        "5. Read Relevant Files\n(safe read_file, size limited)",
        "6. Generate Implementation  —  LLM\n(complete file contents)",
        "7. Apply Changes\n(safe write_file)",
        "8. Run Detected Tests\n(pytest  /  npm test)",
    ]
    for (text, y) in zip(steps, YS):
        box(ax, CX, y, W, H, text, fs=9.3)

    for a, b in zip(YS[:-1], YS[1:]):
        arrow(ax, (CX, a - H / 2.0), (CX, b + H / 2.0))

    diamond(ax, CX, 5.25, 1.7, 0.95, "Tests\npassed?")
    arrow(ax, (CX, YS[-1] - H / 2.0), (CX, 5.25 + 0.475))

    # Yes -> continue down the spine
    yes_y = [3.98, 3.13, 2.28, 1.43]
    yes = [
        "9. Create Branch\n(git checkout -b fix/issue-{n})",
        "10. Commit\n(git add -A  •  git commit -m \"fix: …\")",
        "11. Push Branch\n(git push -u origin fix/issue-{n})",
        "12. Create Pull Request\n(gh pr create  →  closes #issue)",
    ]
    for (text, y) in zip(yes, yes_y):
        box(ax, CX, y, W, H, text, fs=9.3)
    arrow(ax, (CX, 5.25 - 0.475), (CX, yes_y[0] + H / 2.0), text="yes",
          color=GREEN, label_dx=-0.9, label_dy=0.0)
    for a, b in zip(yes_y[:-1], yes_y[1:]):
        arrow(ax, (CX, a - H / 2.0), (CX, b + H / 2.0))

    box(ax, CX, 0.5, W + 1.0, H, "Run complete  —  PR URL written to\n"
        "Second Brain  +  Reviewer stage closed",
        fc=GRN_LT, ec=GREEN, fs=9.3)
    arrow(ax, (CX, yes_y[-1] - H / 2.0), (CX, 0.5 + H / 2.0))

    # No -> repair branch (right column)
    box(ax, 8.1, 4.35, 4.1, 0.9,
        "Auto-Repair  —  LLM\nfeed failure back, request fix",
        fc=RED_LT, ec=RED, fs=9)
    arrow(ax, (CX + 0.85, 5.25), (6.15, 4.5), text="fail", color=RED, rad=0.25)
    arrow(ax, (8.1, 4.85), (5.7, 6.2), text="re-apply  &  retest", color=RED,
          rad=0.35, label_dx=0.6, label_dy=0.1)

    box(ax, 8.1, 2.7, 4.1, 0.9,
        "Attempts exhausted  (MAX_REPAIR_ATTEMPTS)\nPR creation cancelled  •  run failed",
        fc=RED_LT, ec=RED, fs=8.6)
    arrow(ax, (8.1, 3.9), (8.1, 3.15), color=RED)

    return save(fig, "fig2_workflow.png")


# --- Figure 3: Auto-repair loop --------------------------------------------
def diagram_repair():
    fig, ax = new_fig(8.6, 6.2)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)

    box(ax, 3.2, 6.7, 5.0, 1.0, "Run Detected Tests\n(pytest  /  npm test)", fs=10)
    diamond(ax, 3.2, 5.1, 1.6, 0.95, "Passed?")

    box(ax, 3.2, 3.35, 5.0, 0.95,
        "Proceed to delivery\nBranch  →  Commit  →  Push  →  PR",
        fc=GRN_LT, ec=GREEN, fs=9.5)
    arrow(ax, (3.2, 6.2), (3.2, 5.575))
    arrow(ax, (3.2, 4.625), (3.2, 3.825), text="yes", color=GREEN,
          label_dx=-0.85)

    box(ax, 8.9, 5.55, 4.6, 0.95,
        "Feed test failure to LLM\nreceive repaired file contents",
        fc=RED_LT, ec=RED, fs=9)
    arrow(ax, (4.0, 5.1), (6.6, 5.4), text="no", color=RED, label_dx=0.55,
          label_dy=0.15)

    diamond(ax, 8.9, 3.9, 1.7, 0.95, "Attempt <\nMAX?")

    box(ax, 8.9, 2.2, 4.6, 0.95, "Apply repaired files\n& re-run tests",
        fc=LIGHT, ec=BLUE, fs=9)
    arrow(ax, (8.9, 5.075), (8.9, 4.375), color=RED)
    arrow(ax, (8.9, 3.425), (8.9, 2.675), text="yes", color=GREEN,
          label_dx=-0.85, label_dy=0.15)
    arrow(ax, (6.8, 2.2), (3.2, 6.2), text="loop  (attempt k+1)", color=RED,
          rad=0.42, label_dx=-0.3, label_dy=0.25)

    box(ax, 3.2, 1.5, 5.0, 0.9,
        "Final status = failed  •  no PR\nrun recorded in Second Brain",
        fc=RED_LT, ec=RED, fs=9)
    arrow(ax, (8.05, 3.9), (5.7, 1.95), text="no", color=RED, rad=0.2,
          label_dx=0.6, label_dy=0.2)

    return save(fig, "fig3_repair.png")


# --- Figure 4: Second Brain knowledge graph schema --------------------------
def diagram_second_brain():
    fig, ax = new_fig(11.0, 6.0)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)

    box(ax, 6.0, 7.25, 4.2, 0.95, "Execution Run\nGitHub Issue #N", fs=10,
        weight="bold")
    box(ax, 2.2, 7.25, 3.2, 0.95, "GitHub Issue\n& Repository notes", fs=9)
    arrow(ax, (3.8, 7.25), (3.9, 7.25), color=GRAY)
    ax.plot([3.8, 3.9], [7.25, 7.25], color=GRAY, lw=0)

    stages = [("Planner", 2.3), ("Coder", 4.9), ("Tester", 7.5), ("Reviewer", 10.1)]
    for name, cx in stages:
        box(ax, cx, 5.7, 2.05, 0.85, name, fs=9.5)
        arrow(ax, (6.0, 6.75), (cx, 6.125))

    box(ax, 6.0, 4.2, 11.0, 0.85,
        "Each stage is recorded as connected nodes:  LLM Call   •   Tool Use   •   Decision   •   Model",
        fs=9, fc="white", ec=BLUE, ls="--")

    box(ax, 3.4, 2.85, 2.4, 0.85, "Result", fc=GRN_LT, ec=GREEN, fs=9.5)
    box(ax, 6.0, 2.85, 2.4, 0.85, "Error", fc=RED_LT, ec=RED, fs=9.5)
    box(ax, 8.6, 2.85, 2.4, 0.85, "GitHub PR", fc=GRN_LT, ec=GREEN, fs=9.5)

    arrow(ax, (4.0, 3.775), (3.6, 3.30))     # tester -> result
    arrow(ax, (6.0, 3.775), (6.0, 3.30))     # tester -> error
    arrow(ax, (8.5, 3.775), (8.4, 3.30))     # reviewer -> pr

    box(ax, 6.0, 1.05, 11.0, 0.85,
        "All notes live in one Obsidian Vault  →  parsed into NODES + EDGES for the interactive Graph View",
        fs=9.3, weight="bold")

    for sx in (3.4, 6.0, 8.6):
        arrow(ax, (sx, 2.425), (6.0, 1.475) if sx > 6.5 else (sx, 1.475))

    return save(fig, "fig4_second_brain.png")


# ---------------------------------------------------------------------------
# DOCX HELPERS
# ---------------------------------------------------------------------------
def set_cell_bg(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def set_table_borders(table, color="BFBFBF", sz=4):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tblPr.append(borders)


def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    th.set(qn("w:val"), "true")
    trPr.append(th)


def make_table(doc, headers, rows, widths=None, font_size=9.5,
               header_size=9.5, alt=True):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    hdr = table.rows[0].cells
    for j, h in enumerate(headers):
        c = hdr[j]
        set_cell_bg(c, NAVY)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(1)
        r = p.add_run(h)
        r.font.bold = True
        r.font.size = Pt(header_size)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        if widths:
            c.width = Inches(widths[j])
    repeat_header(table.rows[0])
    for i, row in enumerate(rows):
        cells = table.add_row().cells
        for j, val in enumerate(row):
            c = cells[j]
            if alt and i % 2 == 1:
                set_cell_bg(c, "F3F8FC")
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(str(val))
            r.font.size = Pt(font_size)
            r.font.color.rgb = RGBColor(0x26, 0x26, 0x26)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if widths:
                c.width = Inches(widths[j])
    # spacing paragraph after table
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)
    r = sp.add_run("")
    r.font.size = Pt(4)
    return table


def caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.font.size = Pt(9)
    r.font.italic = True
    r.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(10)


def picture(doc, path, width=6.4):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path), width=Inches(width))


def code_block(doc, text):
    for line in text.rstrip("\n").split("\n"):
        p = doc.add_paragraph()
        pr = p._p.get_or_add_pPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:fill"), "F2F2F2")
        pr.append(shd)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.left_indent = Inches(0.15)
        r = p.add_run(line if line else " ")
        r.font.name = "Consolas"
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0x1F, 0x1F, 0x1F)
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)
    sp.add_run(" ")


def h1(doc, text):
    return doc.add_heading(text, level=1)


def h2(doc, text):
    return doc.add_heading(text, level=2)


def h3(doc, text):
    return doc.add_heading(text, level=3)


def para(doc, text, bold=False):
    p = doc.add_paragraph(text)
    if bold:
        for r in p.runs:
            r.font.bold = True
    return p


def bullets(doc, items):
    for it in items:
        doc.add_paragraph(it, style="List Bullet")


def add_toc(doc):
    p = doc.add_paragraph()
    run = p.add_run()
    fld = OxmlElement("w:fldChar")
    fld.set(qn("w:fldCharType"), "begin")
    fld.set(qn("w:dirty"), "true")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = ' TOC \\o "1-3" \\h \\z \\u '
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t")
    t.text = "Right-click here and choose \"Update Field\" to refresh this Table of Contents."
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(fld)
    run._r.append(instr)
    run._r.append(sep)
    run._r.append(t)
    run._r.append(end)


def enable_update_fields(doc):
    settings = doc.settings.element
    uf = OxmlElement("w:updateFields")
    uf.set(qn("w:val"), "true")
    settings.append(uf)


def field_run(p, instr):
    r = p.add_run()
    a = OxmlElement("w:fldChar"); a.set(qn("w:fldCharType"), "begin")
    b = OxmlElement("w:instrText"); b.set(qn("xml:space"), "preserve"); b.text = instr
    c = OxmlElement("w:fldChar"); c.set(qn("w:fldCharType"), "end")
    r._r.append(a)
    r._r.append(b)
    r._r.append(c)
    return r


def style_document(doc):
    for section in doc.sections:
        section.top_margin = Inches(0.9)
        section.bottom_margin = Inches(0.9)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor(0x1A, 0x1A, 0x1A)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15

    for name, size, color in (("Heading 1", 18, NAVY),
                              ("Heading 2", 14.5, BLUE),
                              ("Heading 3", 12, NAVY)):
        st = doc.styles[name]
        st.font.name = "Calibri"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor.from_string(color.lstrip("#"))
        st.paragraph_format.keep_with_next = True
        st.paragraph_format.space_before = Pt(14 if name == "Heading 1" else 10)
        st.paragraph_format.space_after = Pt(6)

    # header & footer
    section = doc.sections[0]
    section.different_first_page_header_footer = True

    hdr = section.header
    hp = hdr.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hr = hp.add_run("Project Isabelle  |  Technical Documentation")
    hr.font.size = Pt(8)
    hr.font.color.rgb = RGBColor(0x7F, 0x7F, 0x7F)

    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = fp.add_run("Page ")
    r1.font.size = Pt(8)
    r1.font.color.rgb = RGBColor(0x7F, 0x7F, 0x7F)
    field_run(fp, "PAGE")
    r2 = fp.add_run(" of ")
    r2.font.size = Pt(8)
    r2.font.color.rgb = RGBColor(0x7F, 0x7F, 0x7F)
    field_run(fp, "NUMPAGES")


def cover_page(doc):
    for _ in range(5):
        doc.add_paragraph()
    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run("PROJECT  ISABELLE")
    r.font.size = Pt(40)
    r.font.bold = True
    r.font.color.rgb = RGBColor.from_string(NAVY.lstrip("#"))

    s = doc.add_paragraph()
    s.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = s.add_run("Autonomous GitHub Coding Agent")
    r.font.size = Pt(20)
    r.font.color.rgb = RGBColor.from_string(BLUE.lstrip("#"))

    s2 = doc.add_paragraph()
    s2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = s2.add_run("with an Obsidian Second Brain")
    r.font.size = Pt(20)
    r.font.color.rgb = RGBColor.from_string(BLUE.lstrip("#"))

    doc.add_paragraph()
    tag = doc.add_paragraph()
    tag.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = tag.add_run("Side-Kick Agent  —  developer-first automation of GitHub Issues into Pull Requests")
    r.font.size = Pt(12)
    r.font.italic = True
    r.font.color.rgb = RGBColor(0x59, 0x59, 0x59)

    doc.add_paragraph()
    doc.add_paragraph()
    for label, value in [("Author", "Ashwin Mehta"),
                         ("GitHub", "https://github.com/0011Ashwin"),
                         ("Repository", "github.com/0011Ashwin/Isabelle"),
                         ("Document Type", "Technical Documentation"),
                         ("Version", "1.0"),
                         ("Date", "13 September 2026")]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(f"{label} :  ")
        r.font.bold = True
        r.font.size = Pt(12)
        r.font.color.rgb = RGBColor.from_string(NAVY.lstrip("#"))
        r2 = p.add_run(value)
        r2.font.size = Pt(12)


def document_control(doc):
    h1(doc, "1.  Document Control")
    make_table(
        doc,
        ["Version", "Date", "Author", "Description"],
        [
            ["1.0", "13 September 2026", "Ashwin Mehta",
             "Initial release — full technical documentation of the "
             "Project Isabelle (Side-Kick Agent) system."],
        ],
        widths=[0.8, 1.4, 1.2, 3.1],
    )
    para(doc, "")
    make_table(
        doc,
        ["Item", "Value"],
        [
            ["Project Name", "Project Isabelle  (Side-Kick Agent)"],
            ["Purpose", "Autonomous GitHub Issue-to-PR coding agent with a persistent "
             "Obsidian knowledge graph (Second Brain)."],
            ["Author / Owner", "Ashwin Mehta"],
            ["GitHub Profile", "https://github.com/0011Ashwin"],
            ["Source Repository", "https://github.com/0011Ashwin/Isabelle"],
            ["Backend", "Python 3.14  •  FastAPI  •  Uvicorn  •  Anthropic SDK"],
            ["Frontend", "React 19  •  Vite 8  •  oxlint"],
            ["LLM Routing", "OmniRoute (OpenAI / Anthropic compatible)  •  auto/best-free"],
            ["Audience", "Engineering teams, maintainers and contributors"],
        ],
        widths=[1.6, 4.9],
    )


def build_document():
    doc = Document()
    style_document(doc)

    # ---- Cover ---------------------------------------------------------
    cover_page(doc)
    doc.add_page_break()

    # ---- TOC -----------------------------------------------------------
    toc_title = doc.add_paragraph()
    tr = toc_title.add_run("Table of Contents")
    tr.font.size = Pt(22)
    tr.font.bold = True
    tr.font.color.rgb = RGBColor.from_string(NAVY.lstrip("#"))
    add_toc(doc)
    doc.add_page_break()

    # ---- Document control ----------------------------------------------
    document_control(doc)
    doc.add_page_break()

    # ====================================================================
    # 2. EXECUTIVE SUMMARY
    # ====================================================================
    h1(doc, "2.  Executive Summary")
    para(doc, "Project Isabelle is an autonomous software engineering agent that turns a GitHub Issue "
              "into a complete, tested and reviewed Pull Request without manual coding. Given a "
              "repository and an issue number, the agent clones the repository, plans a solution with a "
              "large language model, reads the relevant source files, implements the fix, runs the "
              "project’s test suite, repairs any failing tests automatically in an iterative loop, and "
              "finally creates a feature branch, commits, pushes and opens a Pull Request via the "
              "GitHub CLI.")
    para(doc, "The system is differentiated by its Second Brain architecture: every run, workflow step, "
              "LLM invocation, tool use, design decision, error trace and delivery event is stored as an "
              "interconnected Markdown note — using Obsidian WikiLinks — inside a local knowledge vault. "
              "This historical graph can be inspected natively in Obsidian or interactively through an "
              "integrated HTML5 canvas visualizer in the React dashboard.")
    para(doc, "Project Isabelle is built on FastAPI with Server-Sent Events for live progress streaming, "
              "model routing through the OmniRoute inference layer, and a modern React 19 interface, all "
              "developed by Ashwin Mehta.")

    # ====================================================================
    # 3. PROJECT OVERVIEW
    # ====================================================================
    h1(doc, "3.  Project Overview")

    h2(doc, "3.1  Background & Purpose")
    para(doc, "Engineering teams spend significant time on mechanical but time-consuming activities: "
              "understanding an issue, locating the responsible code, implementing the change, running "
              "tests, and opening a Pull Request. Project Isabelle automates this pipeline while keeping a "
              "complete, human-readable record of every decision — the Second Brain. It is designed to be "
              "a reliable engineering teammate rather than a code generator.")

    h2(doc, "3.2  Problem Statement")
    bullets(doc, [
        "Every issue-to-PR cycle repeats the same mechanical steps across projects.",
        "Test failures after a change are handled by ad-hoc, manual loops.",
        "Engineering knowledge (why and how a fix was made) is rarely persisted in an inspectable form.",
        "Model selection and local/remote inference switching introduce infrastructure friction.",
    ])

    h2(doc, "3.3  Solution Overview")
    bullets(doc, [
        "A 12-step autonomous workflow from issue fetch to PR creation.",
        "An automatic test-repair loop bounded by MAX_REPAIR_ATTEMPTS.",
        "A persistent Obsidian Markdown vault acting as the agent’s Second Brain.",
        "A FastAPI + SSE backend with a React dashboard for live supervision.",
        "OmniRoute-compatible LLM routing with a thinking-tolerant text extractor.",
    ])

    # ====================================================================
    # 4. KEY FEATURES
    # ====================================================================
    h1(doc, "4.  Key Features")
    make_table(
        doc,
        ["Feature", "Description"],
        [
            ["Autonomous Issue→PR pipeline",
             "Stage orchestrator that runs Planner → Coder → Tester → Reviewer end-to-end "
             "with no manual code edits."],
            ["Obsidian Second Brain",
             "Every run, step, LLM call, tool use, decision, error and delivery is stored as "
             "linked Markdown notes using Obsidian WikiLinks ([[Node]])."],
            ["Interactive 2D graph visualizer",
             "HTML5 canvas graph in the dashboard that inspects vault nodes, edges and their "
             "type-colored categories."],
            ["Auto-repair loop",
             "Test failures are captured and fed back to the LLM for iterative self-healing, "
             "up to MAX_REPAIR_ATTEMPTS."],
            ["FastAPI & SSE streaming backend",
             "Real-time server streaming of agent logs to the web dashboard via "
             "Server-Sent Events."],
            ["OmniRoute LLM integration",
             "Local/remote inference routing through standard OpenAI/Anthropic client "
             "interfaces, default model auto/best-free."],
            ["React 19 dashboard",
             "Vite-based UI for repositories, issues, workflow monitoring, configuration and "
             "the knowledge-graph viewer."],
        ],
        widths=[2.0, 4.5],
    )

    # ====================================================================
    # 5. TECHNOLOGY STACK
    # ====================================================================
    h1(doc, "5.  Technology Stack")
    make_table(
        doc,
        ["Layer", "Technology", "Role"],
        [
            ["Backend API", "FastAPI + Uvicorn", "REST endpoints and SSE streaming on port 8787 (server.py)."],
            ["Agent engine", "Python 3.14 + Anthropic SDK", "LLM orchestration, file/git operations and the workflow (agent.py)."],
            ["Second Brain", "Obsidian Markdown vault", "Persistent knowledge graph and historical record (obsidian.py)."],
            ["Frontend", "React 19 + Vite 8", "Interactive web dashboard (components under frontend/src)."],
            ["LLM routing", "OmniRoute", "Model fallback and routing to free models via an Anthropic-compatible endpoint."],
            ["CLI & git", "GitHub CLI (gh)", "Issues, clone, branch, commit, push, PR creation and merge."],
            ["Linting", "oxlint", "Fast JavaScript/TypeScript linting for the frontend."],
        ],
        widths=[1.2, 2.0, 3.3],
    )

    # ====================================================================
    # 6. SYSTEM ARCHITECTURE
    # ====================================================================
    h1(doc, "6.  System Architecture")
    para(doc, "The system is a layered pipeline. The FastAPI dashboard host exposes REST and SSE "
              "endpoints; the agent orchestrator drives the four workflow stages; each stage invokes "
              "either the LLM, a local tool, or the GitHub CLI; and every interaction is recorded into the "
              "Obsidian vault, which powers the final graph view.")
    picture(doc, diagram_architecture(), width=6.4)
    caption(doc, "Figure 1 — High-level system architecture")
    make_table(
        doc,
        ["Component", "Location", "Responsibility"],
        [
            ["Dashboard Host", "server.py", "FastAPI app, CORS middleware, REST endpoints and SSE event streaming."],
            ["Agent Orchestrator", "agent.py", "The 12-step Issue→PR pipeline plus LLM, tool and GitHub helpers."],
            ["Second Brain", "obsidian.py", "Vault folder management, note generation and graph data parsing."],
            ["Frontend Dashboard", "frontend/src", "React components for repos, issues, workflow, config and graph."],
            ["Workspaces", "workspaces/<repo>", "Cloned target repositories the agent operates on."],
            ["Obsidian Vault", "obsidian_vault/", "Persistent Markdown knowledge graph."],
        ],
        widths=[1.4, 1.9, 3.2],
    )

    # ====================================================================
    # 7. REPOSITORY STRUCTURE
    # ====================================================================
    h1(doc, "7.  Repository Structure")
    para(doc, "The repository is organised around three Python modules that form the backend, a React "
              "frontend, and the knowledge vault.")
    make_table(
        doc,
        ["Path", "Description"],
        [
            [".env / .env.example", "Runtime configuration (base URL, API key, model, AUTO_PR, repair limits)."],
            ["agent.py", "Core autonomous coding-agent workflow and prompt logic (12 steps)."],
            ["server.py", "FastAPI server: CORS middleware, REST endpoints and SSE streaming."],
            ["obsidian.py", "Obsidian Second Brain note generator and graph parser."],
            ["requirements.txt / pyproject.toml", "Python dependencies and project metadata."],
            ["test_omniroute.py", "Thin connectivity test for the OmniRoute endpoint."],
            ["update-suggestion.txt", "Curated roadmap of UI, backend and architecture improvements."],
            ["obsidian_vault/", "Markdown knowledge graph: Agents, Steps, LLM_Calls, Tools, Models, "
             "Decisions, Errors, Results, GitHub."],
            ["frontend/", "React 19 + Vite dashboard (App.jsx, panels, canvas graph)."],
            ["workspaces/", "Cloned target repositories the agent clones into and modifies."],
        ],
        widths=[2.0, 4.5],
    )

    # ====================================================================
    # 8. AUTONOMOUS WORKFLOW
    # ====================================================================
    h1(doc, "8.  Autonomous Workflow — Issue to Pull Request")
    para(doc, "solve_issue() in agent.py executes the following end-to-end flow. The planner and coder "
              "stages communicate with the LLM through strict marker-based protocols that are parsed and "
              "validated before any file is touched.")
    picture(doc, diagram_workflow(), width=5.5)
    caption(doc, "Figure 2 — Autonomous Issue-to-Pull-Request workflow")
    make_table(
        doc,
        ["#", "Step", "Mechanism", "Output"],
        [
            ["1", "Fetch GitHub Issue", "gh issue view", "Title, body, labels, comments"],
            ["2", "Prepare repository", "gh repo clone into workspaces/<name>", "Local Git workspace"],
            ["3", "Read repository structure", "os.walk, excluding build/vendor dirs", "Sorted file list"],
            ["4", "Plan solution (Planner)", "OmniRoute LLM  (marker protocol)", "Approach + target files"],
            ["5", "Read relevant files", "Safe read_file with path guard", "File contents for context"],
            ["6", "Generate implementation (Coder)", "OmniRoute LLM  (complete files)", "File changes + PR text"],
            ["7", "Apply changes", "write_file (path-safe)", "Files written to workspace"],
            ["8", "Run tests", "detect_test_command → pytest / npm test", "Pass / fail + output"],
            ["9", "Auto-repair on failure", "Repair prompt + retry loop", "Corrected file contents"],
            ["10", "Branch & commit", "git checkout -b fix/issue-{n}  •  git commit", "Feature branch"],
            ["11", "Push branch", "git push -u origin", "Remote branch"],
            ["12", "Create Pull Request", "gh pr create", "PR URL (logged to Second Brain)"],
        ],
        widths=[0.4, 2.0, 2.2, 1.9],
    )

    # ---- marker protocol table
    h2(doc, "8.1  LLM Marker Protocol")
    make_table(
        doc,
        ["Marker", "Stage", "Purpose"],
        [
            ["<<<APPROACH_START>>> / <<<APPROACH_END>>>", "Planner", "Structured solution approach."],
            ["<<<FILES_START>>> / <<<FILES_END>>>", "Planner", "Existing files to inspect (validated against repo)."],
            ["<<<FILE_START>>> PATH: … <<<FILE_END>>>", "Coder / Repair", "Complete file content for a changed file."],
            ["```filename: path …```  blocks", "Coder / Repair", "Alternative fenced format for file content."],
            ["<<<PR_DESCRIPTION_START>>> / <<<PR_DESCRIPTION_END>>>", "Coder / Repair", "Markdown body used for the Pull Request."],
        ],
        widths=[2.9, 1.1, 2.5],
    )

    # ====================================================================
    # 9. CORE MODULES
    # ====================================================================
    h1(doc, "9.  Core Modules")

    h2(doc, "9.1  agent.py — the orchestration engine")
    make_table(
        doc,
        ["Function", "Purpose"],
        [
            ["call_llm / call_llm_with_retry", "Sends a prompt to OmniRoute, extracts visible text, retries once on invalid format."],
            ["is_valid_plan_response / extract_plan", "Validates and parses Planner markers into approach + file selection."],
            ["is_valid_fix_response / extract_file_changes", "Parses generated file changes and PR description from model output."],
            ["get_issue / get_github_user / get_user_repositories / get_repo_issues / merge_pr", "GitHub data access and merge operations via the gh CLI."],
            ["prepare_repository", "Clones (or reuses) the repository into workspaces/<name> and pins the base branch."],
            ["get_repo_structure", "Returns the sorted file list of the active repository."],
            ["is_safe_relative_path / read_file / write_file", "Path-guarded, size-limited file I/O that prevents escaping the repo root."],
            ["detect_test_command / run_tests", "Detects and executes the project test suite."],
            ["apply_changes", "Writes every generated file to the workspace."],
            ["repair_from_test_failure", "Sends failing test output back to the LLM and extracts a corrective patch."],
            ["create_branch / commit_changes / push_branch / create_pr", "Git and GitHub delivery of the fix."],
            ["solve_issue", "The end-to-end 12-step autonomous workflow."],
        ],
        widths=[2.5, 4.0],
    )

    h2(doc, "9.2  server.py — API & SSE streaming")
    para(doc, "The server wraps agent functions into a REST API. Each /api/solve request creates a "
              "JobStatus object and runs the workflow on a background daemon thread. A LogCapture stdout "
              "buffer intercepts the agent’s print output, classifies each line (info, error, success, "
              "action, section, highlight) and pushes it to the job’s log queue, which the SSE endpoint "
              "streams to the dashboard.")
    make_table(
        doc,
        ["Component", "Purpose"],
        [
            ["JobStatus", "Per-job state: logs, status, result, error, plus a thread-safe log queue."],
            ["LogCapture (StringIO)", "Captures agent stdout and classifies log lines for the UI."],
            ["solve_issue worker", "Runs the workflow in a daemon thread per job (concurrency-safe)."],
            ["EventSourceResponse", "Streams live logs and the final job status as Server-Sent Events."],
        ],
        widths=[2.2, 4.3],
    )

    h2(doc, "9.3  obsidian.py — the Second Brain")
    make_table(
        doc,
        ["Method", "Purpose"],
        [
            ["_ensure_folders / init_core_nodes", "Creates the vault folders and bootstraps index, orchestrator, tool and model nodes."],
            ["log_run_start", "Creates repository, issue and execution-run nodes when a job starts."],
            ["log_planner_step", "Records planner LLM call, decision and step nodes."],
            ["log_coder_step", "Records coder LLM call, implementation decision and step (per attempt)."],
            ["log_tester_step", "Records test result or error nodes for every attempt."],
            ["log_reviewer_step", "Records the PR, final result and reviewer step, and closes the run node."],
            ["_write_note", "Writes a Markdown note with YAML frontmatter and WikiLinks."],
            ["get_graph_data", "Parses all notes into nodes and WikiLink edges for graph rendering."],
            ["get_vault_summary", "Returns vault path, note count and edge count."],
        ],
        widths=[2.4, 4.1],
    )

    h2(doc, "9.4  frontend — the dashboard")
    make_table(
        doc,
        ["Component", "Purpose"],
        [
            ["Navbar", "Top-level branding and navigation."],
            ["RepoPanel", "Browse visible GitHub repositories (limit 50)."],
            ["IssuePanel", "List and inspect open issues for a selected repository."],
            ["WorkflowPanel", "Start solve jobs, stream live logs and expose PR actions."],
            ["ObsidianGraphPanel", "Interactive 2D canvas graph of the vault nodes and edges."],
            ["ConfigPanel", "Edit runtime configuration (base URL, model, auto-PR, repair attempts)."],
            ["VectorBackground", "Decorative animated background."],
        ],
        widths=[1.9, 4.6],
    )

    # ====================================================================
    # 10. AUTO-REPAIR LOOP
    # ====================================================================
    h1(doc, "10.  Auto-Repair Loop")
    para(doc, "When the detected test suite fails, the agent does not give up immediately. It captures the "
              "test output together with the current state of the modified files and asks the LLM for a "
              "repair. The repaired files are applied and the tests are re-run — up to MAX_REPAIR_ATTEMPTS. "
              "If the suite never passes, PR creation is cancelled and the run is marked failed in the "
              "Second Brain.")
    picture(doc, diagram_repair(), width=6.2)
    caption(doc, "Figure 3 — Automatic test-repair loop")

    # ====================================================================
    # 11. OBSIDIAN SECOND BRAIN & KNOWLEDGE GRAPH
    # ====================================================================
    h1(doc, "11.  Obsidian Second Brain & Knowledge Graph")
    para(doc, "Every execution writes a set of interconnected notes. In Obsidian Desktop the vault opens "
              "directly with its native graph view; the dashboard graph panel renders the same data from "
              "get_graph_data(). The graph schema below shows how runs, stages and outcomes relate.")
    picture(doc, diagram_second_brain(), width=6.4)
    caption(doc, "Figure 4 — Second Brain knowledge-graph schema")
    make_table(
        doc,
        ["Vault Folder", "Contents", "Node Types"],
        [
            ["Agents", "Execution-run nodes per issue", "run"],
            ["Steps", "Planner / Coder / Tester / Reviewer stage nodes", "step"],
            ["LLM_Calls", "Records of every model invocation per stage", "llm_call"],
            ["Tools", "Registered tool definitions and uses", "tool"],
            ["GitHub", "Repositories, Issues and Pull Requests", "github_repo, github_issue, github_pr"],
            ["Decisions", "Approach and implementation-strategy notes", "decision"],
            ["Errors", "Test-failure and error traces", "error"],
            ["Results", "Stage- and run-level outcomes", "result"],
            ["Models", "LLM engine notes", "model"],
        ],
        widths=[1.2, 2.9, 2.4],
    )
    make_table(
        doc,
        ["Node Type", "Graph Colour", "Node Type", "Graph Colour"],
        [
            ["index", "#8b5cf6", "llm_call", "#ec4899"],
            ["run", "#06b6d4", "tool", "#f59e0b"],
            ["step", "#10b981", "model", "#a855f7"],
            ["decision", "#84cc16", "result", "#22c55e"],
            ["error", "#ef4444", "github_repo", "#64748b"],
            ["github_issue", "#0284c7", "github_pr", "#16a34a"],
            ["agent_system", "#6366f1", "orchestrator", "#3b82f6"],
        ],
        widths=[1.3, 1.9, 1.3, 1.9],
    )

    # ====================================================================
    # 12. API REFERENCE
    # ====================================================================
    h1(doc, "12.  API Reference")
    para(doc, "The backend runs at http://localhost:8787 and exposes the following endpoints.")
    make_table(
        doc,
        ["Method", "Endpoint", "Description"],
        [
            ["GET", "/api/health", "Health check returning { status: ok }."],
            ["GET", "/api/config", "Returns current runtime configuration."],
            ["POST", "/api/config", "Updates runtime configuration and reinitialises the client and vault."],
            ["GET", "/api/obsidian/vault", "Vault summary (path, note and edge counts)."],
            ["GET", "/api/obsidian/graph", "Nodes and edges parsed from the vault for graph rendering."],
            ["GET", "/api/github/user", "Authenticated GitHub user details via gh CLI."],
            ["GET", "/api/github/repos", "List user repositories (limit 50)."],
            ["GET", "/api/github/repos/{owner}/{repo}/issues", "List open issues (limit 30)."],
            ["POST", "/api/solve", "Start an autonomous solve for repo + issue (background thread)."],
            ["GET", "/api/solve/{job_id}/status", "Poll the status of a solve job."],
            ["GET", "/api/solve/{job_id}/stream", "SSE stream of live job logs and final result."],
            ["POST", "/api/merge", "Merge a pull request (method: merge / squash / rebase)."],
        ],
        widths=[0.8, 2.9, 2.8],
    )

    # ====================================================================
    # 13. CONFIGURATION REFERENCE
    # ====================================================================
    h1(doc, "13.  Configuration Reference")
    para(doc, "Configuration is read from environment variables (or a .env file) via the dotenv loader.")
    make_table(
        doc,
        ["Variable", "Default", "Description"],
        [
            ["ANTHROPIC_API_KEY", "omniroute-secret-key", "API key for the OmniRoute / Anthropic-compatible endpoint."],
            ["ANTHROPIC_BASE_URL", "http://localhost:20128", "Base URL of the local OmniRoute proxy or compatible API."],
            ["ANTHROPIC_MODEL", "auto/best-free", "Target model identifier routed by OmniRoute."],
            ["AUTO_PR", "true", "Automatically commit, push and open a PR when tests pass."],
            ["MAX_REPAIR_ATTEMPTS", "3", "Number of automatic repair iterations before a run is cancelled."],
            ["MAX_FILE_SIZE", "150000", "Maximum file size (bytes) included in the LLM context."],
            ["OBSIDIAN_VAULT_PATH", "<project>/obsidian_vault", "Location of the Obsidian Second Brain vault."],
            ["OBSIDIAN_ENABLED", "true", "Enable or disable knowledge-graph note generation."],
            ["GITHUB_TOKEN", "(optional)", "Optional token for GitHub operations via the gh CLI."],
        ],
        widths=[1.9, 1.9, 2.7],
    )

    # ====================================================================
    # 14. INSTALLATION & SETUP
    # ====================================================================
    h1(doc, "14.  Installation & Setup")

    h2(doc, "14.1  Prerequisites")
    bullets(doc, [
        "Python 3.10 or later (recommended: 3.14).",
        "Node.js 18+ and npm for the frontend.",
        "GitHub CLI (gh) authenticated with gh auth login.",
        "An OmniRoute (or Anthropic-compatible) proxy running locally (default http://localhost:20128).",
    ])

    h2(doc, "14.2  Environment configuration")
    para(doc, "Create a .env file in the project root:")
    code_block(doc, """ANTHROPIC_BASE_URL=http://localhost:20128
ANTHROPIC_API_KEY=omniroute-secret-key
ANTHROPIC_MODEL=auto/best-free
AUTO_PR=true
MAX_REPAIR_ATTEMPTS=3
OBSIDIAN_VAULT_PATH=obsidian_vault
OBSIDIAN_ENABLED=true""")

    h2(doc, "14.3  Backend")
    code_block(doc, """# Install Python dependencies
pip install -r requirements.txt

# Start the FastAPI + SSE server (port 8787)
python server.py""")

    h2(doc, "14.4  Frontend")
    code_block(doc, """cd frontend
npm install
npm run dev        # dashboard at http://localhost:5173""")

    # ====================================================================
    # 15. USAGE GUIDE
    # ====================================================================
    h1(doc, "15.  Usage Guide")

    h2(doc, "15.1  CLI mode")
    para(doc, "Run agent.py directly and answer the two prompts:")
    code_block(doc, """python agent.py
# GitHub repo (e.g. 0011Ashwin/test-repo): 0011Ashwin/my-repo
# Issue number to fix: 12""")

    h2(doc, "15.2  Web dashboard")
    bullets(doc, [
        "Select a repository in RepoPanel and an open issue in IssuePanel.",
        "Click Solve Issue in WorkflowPanel to start the autonomous run.",
        "Follow the live, classified logs streamed over SSE.",
        "Inspect the resulting PR and merge it with one click from the dashboard.",
        "Explore the Second Brain graph in the Obsidian panel.",
        "Adjust base URL, model, auto-PR and repair limits via ConfigPanel.",
    ])

    h2(doc, "15.3  Dry-run mode")
    para(doc, "Setting AUTO_PR=false stops the workflow after tests pass — before branch creation, commit, "
              "push and PR. This mode lets a human review the diff first.")

    # ====================================================================
    # 16. WORKSPACES
    # ====================================================================
    h1(doc, "16.  Managed Workspaces")
    para(doc, "Target repositories are cloned into the workspaces/ directory of the agent. The current "
              "workspaces checked out on this machine are:")
    make_table(
        doc,
        ["Workspace", "Kind"],
        [
            ["Amour---Shared-Memory-Lane-02", "Capacitor/Android + Firebase applet project."],
            ["Apex-Automations-GenAI-APAC-Edition", "Automation project (GenAI APAC edition)."],
            ["Deep-Agent-Flow", "Agent-flow experimentation repository."],
            ["Excalidraw-MCP-Diagram-Agent", "Excalidraw MCP diagram agent."],
            ["Isabelle", "Companion / sandbox repository for this project."],
            ["LangGraph-work", "LangGraph notebooks and experiments."],
            ["LLM-Gateways", "LLM gateway experiments (notebooks)."],
            ["Project---Siya", "Full-stack trip-planning agent with FastAPI backend and TypeScript frontend."],
        ],
        widths=[2.6, 3.9],
    )

    # ====================================================================
    # 17. SECURITY CONSIDERATIONS
    # ====================================================================
    h1(doc, "17.  Security Considerations")
    make_table(
        doc,
        ["Area", "Approach"],
        [
            ["Path safety", "is_safe_relative_path() rejects absolute paths and any path that resolves outside the repository root."],
            ["File size", "MAX_FILE_SIZE caps the size of files loaded into the model context."],
            ["Shell execution", "run_command() executes inside the active workspace working directory only."],
            ["Secrets", "API keys are read from .env and never written into logs; trailing-whitespace header values are rejected to avoid invalid HTTP headers."],
            ["Delivery gate", "A PR is opened only after the test suite passes; AUTO_PR=false provides a human-review stage."],
            ["CORS", "allow_origins=[\"*\"] is intended for the local single-user dashboard — tighten in production deployments."],
            ["Trusted workspaces", "Shell commands run with the local shell; only clone repositories you trust."],
        ],
        widths=[1.5, 5.0],
    )

    # ====================================================================
    # 18. FUTURE ROADMAP
    # ====================================================================
    h1(doc, "18.  Future Roadmap")
    para(doc, "The following improvements are captured in update-suggestion.txt and are planned or "
              "under consideration.")
    make_table(
        doc,
        ["Area", "Suggestion"],
        [
            ["UI", "Repo/issue search and pagination; split/unified diff viewer; PR management tab; Markdown issue rendering; run-history drawer; fluid responsive canvas."],
            ["Backend", "Persist config updates to .env; structured JSON SSE events; interactive read-edit-test tool loops; user-defined branch and commit templates; GITHUB_TOKEN configuration in the UI; approval step before PR creation."],
            ["Architecture", "Remove the unused streamlit dependency; unify product naming (Isabelle / Side-Kick Agent); fix emoji and UTF-8 encoding issues."],
        ],
        widths=[1.2, 5.3],
    )

    # ====================================================================
    # 19. AUTHOR & CONTACT
    # ====================================================================
    h1(doc, "19.  Author & Contact")
    make_table(
        doc,
        ["Item", "Detail"],
        [
            ["Author", "Ashwin Mehta"],
            ["Role", "Developer & Project Lead"],
            ["GitHub Profile", "https://github.com/0011Ashwin"],
            ["Project Repository", "https://github.com/0011Ashwin/Isabelle"],
            ["Documentation Version", "1.0  (13 September 2026)"],
        ],
        widths=[1.8, 4.7],
    )

    # ====================================================================
    # APPENDIX: DEPENDENCIES
    # ====================================================================
    doc.add_page_break()
    h1(doc, "Appendix A — Python Dependencies")
    make_table(
        doc,
        ["Package", "Version", "Purpose"],
        [
            ["fastapi", ">= 0.110.0", "REST API framework for the backend server."],
            ["uvicorn", ">= 0.28.0", "ASGI server running FastAPI."],
            ["sse-starlette", ">= 2.0.0", "Server-Sent Events streaming for live logs."],
            ["pydantic", ">= 2.6.0", "Request / response validation models."],
            ["requests", ">= 2.31.0", "HTTP client utility."],
            ["python-dotenv", ">= 1.0.0", "Loads configuration from the .env file."],
            ["anthropic", ">= 0.20.0", "Official Anthropic SDK client for LLM calls."],
            ["streamlit", ">= 1.30.0", "Legacy dependency — unused, scheduled for removal."],
        ],
        widths=[1.7, 1.4, 3.4],
    )

    h1(doc, "Appendix B — Glossary")
    make_table(
        doc,
        ["Term", "Definition"],
        [
            ["OmniRoute", "Inference gateway exposing OpenAI/Anthropic-compatible APIs; default endpoint http://localhost:20128."],
            ["Second Brain", "A persistent Obsidian Markdown vault that records the agent’s complete execution history."],
            ["SSE", "Server-Sent Events; a unidirectional HTTP streaming channel used for live job logs."],
            ["WikiLink", "Obsidian note reference syntax of the form [[Note Name]] used to connect notes."],
            ["Auto-repair loop", "Iterative feedback of failing test output to the LLM until tests pass or attempts are exhausted."],
            ["Workspace", "A cloned target repository stored under workspaces/<repo>."],
        ],
        widths=[1.5, 5.0],
    )

    # Close-out
    enable_update_fields(doc)
    doc.save(OUT_DOCX)
    print(f"Saved: {OUT_DOCX}")


if __name__ == "__main__":
    build_document()
    print("Diagrams:")
    for f in sorted(DIA.glob("*.png")):
        print("  ", f)