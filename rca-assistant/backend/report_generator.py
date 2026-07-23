"""
report_generator.py
Builds a clean, professional PDF report from a structured RCA summary.
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, ListFlowable, ListItem
)
import os
import datetime

EXPORT_DIR = os.path.join(os.path.dirname(__file__), "..", "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)


def build_pdf_report(summary: dict) -> str:
    """
    summary: dict matching the schema produced by extract_structured_summary()
    Returns the file path of the generated PDF.
    """
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"RCA_Report_{timestamp}.pdf"
    filepath = os.path.join(EXPORT_DIR, filename)

    doc = SimpleDocTemplate(filepath, pagesize=A4,
                             topMargin=2*cm, bottomMargin=2*cm,
                             leftMargin=2*cm, rightMargin=2*cm)
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "TitleStyle", parent=styles["Title"], fontSize=18, spaceAfter=12
    )
    heading_style = ParagraphStyle(
        "HeadingStyle", parent=styles["Heading2"], spaceBefore=14, spaceAfter=6,
        textColor=colors.HexColor("#1f2d3d")
    )
    body_style = styles["BodyText"]

    story = []

    story.append(Paragraph("Root Cause Analysis Report", title_style))
    story.append(Paragraph(
        f"Method used: {summary.get('method', 'N/A')} &nbsp;&nbsp;|&nbsp;&nbsp; "
        f"Generated: {datetime.datetime.now().strftime('%d %b %Y, %H:%M')}",
        body_style
    ))
    story.append(Spacer(1, 12))

    # Problem statement
    story.append(Paragraph("Problem Statement", heading_style))
    story.append(Paragraph(summary.get("problem_statement", "Not specified"), body_style))

    # 5 Whys chain
    cause_chain = summary.get("cause_chain") or []
    if cause_chain:
        story.append(Paragraph("Cause Chain (5 Whys)", heading_style))
        items = [ListItem(Paragraph(step, body_style)) for step in cause_chain]
        story.append(ListFlowable(items, bulletType="1"))

    # Fishbone categories
    categories = summary.get("categories") or {}
    active_categories = {k: v for k, v in categories.items() if v}
    if active_categories:
        story.append(Paragraph("Fishbone Categories (6M)", heading_style))
        table_data = [["Category", "Finding"]]
        for cat, finding in categories.items():
            table_data.append([cat, finding if finding else "-"])
        t = Table(table_data, colWidths=[4*cm, 11*cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2d3d")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f6f8")]),
        ]))
        story.append(t)

    # Root cause
    story.append(Paragraph("Root Cause", heading_style))
    story.append(Paragraph(f"<b>{summary.get('root_cause', 'Not determined')}</b>", body_style))

    # Corrective actions
    actions = summary.get("corrective_actions") or []
    if actions:
        story.append(Paragraph("Recommended Corrective Actions", heading_style))
        items = [ListItem(Paragraph(a, body_style)) for a in actions]
        story.append(ListFlowable(items, bulletType="bullet"))

    doc.build(story)
    return filepath
