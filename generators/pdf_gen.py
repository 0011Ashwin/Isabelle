"""PDF report generation for Isabelle."""

from datetime import datetime
from pathlib import Path
from typing import Any

from .document_gen import EXPORT_DIR


def generate_issue_pdf(
    issue_data: dict[str, Any],
    repo_name: str = "",
    plan_data: dict[str, Any] | None = None,
    test_results: dict[str, Any] | None = None,
) -> str:
    """Create a readable PDF technical report from issue and pipeline facts."""
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import inch
        from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
    except ImportError as exc:
        raise RuntimeError(
            "PDF generation requires reportlab. Install project dependencies "
            "with: python -m pip install -r requirements.txt"
        ) from exc

    issue_number = issue_data.get("number", "report")
    filename = f"issue_{issue_number}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    path = EXPORT_DIR / filename
    styles = getSampleStyleSheet()
    document = SimpleDocTemplate(
        str(path),
        pagesize=letter,
        rightMargin=0.7 * inch,
        leftMargin=0.7 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch,
    )
    story = [
        Paragraph("ISABELLE AUTONOMOUS AGENT", styles["Title"]),
        Paragraph(str(issue_data.get("title", "Technical Resolution Report")), styles["Heading1"]),
        Paragraph(f"Repository: {repo_name or 'Local Project'}", styles["Normal"]),
        Spacer(1, 0.2 * inch),
        Paragraph("<b>Issue</b>", styles["Heading2"]),
        Paragraph(str(issue_data.get("body") or "No issue body provided."), styles["BodyText"]),
    ]
    if plan_data:
        story.extend([
            Paragraph("Approach", styles["Heading2"]),
            Paragraph(str(plan_data.get("approach", "No approach recorded.")), styles["BodyText"]),
        ])
    if test_results:
        story.extend([
            Paragraph("Verification", styles["Heading2"]),
            Paragraph(str(test_results.get("output") or test_results), styles["BodyText"]),
        ])
    document.build(story)
    return str(path)
