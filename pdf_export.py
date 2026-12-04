"""
pdf_export.py
-------------
Turns the markdown text returned by your travel agent into a clean PDF.

Usage:
    from pdf_export import build_trip_pdf
    pdf_bytes = build_trip_pdf(markdown_text, title="Hyderabad to Bangkok", subtitle="7 days | 2 travellers")

Requires:  pip install reportlab
"""

import io
import re
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ACCENT = colors.HexColor("#4f46e5")
LIGHT = colors.HexColor("#eef2ff")
GREY = colors.HexColor("#6b7280")


# ------------------------------------------------------------------
# Text cleaning
# ------------------------------------------------------------------
# PDF's built-in fonts only support Western characters, so we swap
# common symbols (like the rupee sign and arrows) for safe versions.
_REPLACEMENTS = {
    "\u20b9": "Rs. ",   # ₹
    "\u2192": "->",     # →
    "\u2190": "<-",     # ←
    "\u2194": "<->",    # ↔
    "\u2248": "~",      # ≈
    "\u2713": "",       # ✓
    "\u2714": "",       # ✔
    "\u00a0": " ",      # non-breaking space
    "\u202f": " ",      # narrow no-break space
    "\u200b": "",       # zero-width space
    "\u2011": "-",      # non-breaking hyphen
}


def _safe_text(text: str) -> str:
    for old, new in _REPLACEMENTS.items():
        text = text.replace(old, new)
    # Drop anything the standard PDF font can't draw (emoji, etc.)
    return text.encode("cp1252", errors="ignore").decode("cp1252")


def _inline(text: str) -> str:
    """Convert inline markdown (bold, italic, code) into ReportLab markup."""
    text = text.replace("<br>", "\n").replace("<br/>", "\n").replace("<br />", "\n")
    text = escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"__(.+?)__", r"<b>\1</b>", text)
    text = re.sub(r"(?<![\*\w])\*(?!\s)(.+?)(?<!\s)\*(?![\*\w])", r"<i>\1</i>", text)
    text = re.sub(r"`(.+?)`", r'<font name="Courier">\1</font>', text)
    return text.replace("\n", "<br/>")


# ------------------------------------------------------------------
# Styles
# ------------------------------------------------------------------
def _build_styles() -> dict:
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "TripTitle", parent=base["Title"], fontSize=22, leading=26,
            textColor=ACCENT, alignment=TA_LEFT, spaceAfter=4,
        ),
        "subtitle": ParagraphStyle(
            "TripSubtitle", parent=base["Normal"], fontSize=10,
            textColor=GREY, spaceAfter=10,
        ),
        "h1": ParagraphStyle("H1", parent=base["Heading1"], fontSize=17, textColor=ACCENT, spaceBefore=12, spaceAfter=6),
        "h2": ParagraphStyle("H2", parent=base["Heading2"], fontSize=14, textColor=ACCENT, spaceBefore=12, spaceAfter=5),
        "h3": ParagraphStyle("H3", parent=base["Heading3"], fontSize=12, textColor=colors.HexColor("#111827"), spaceBefore=9, spaceAfter=4),
        "body": ParagraphStyle("Body", parent=base["BodyText"], fontSize=10, leading=14, spaceAfter=4),
        "bullet": ParagraphStyle("Bullet", parent=base["BodyText"], fontSize=10, leading=14, leftIndent=14, bulletIndent=3, spaceAfter=2),
        "cell": ParagraphStyle("Cell", parent=base["BodyText"], fontSize=8.5, leading=11),
        "cell_head": ParagraphStyle("CellHead", parent=base["BodyText"], fontSize=8.5, leading=11, textColor=colors.white, fontName="Helvetica-Bold"),
    }


# ------------------------------------------------------------------
# Markdown table -> ReportLab Table
# ------------------------------------------------------------------
_SEPARATOR_ROW = re.compile(r"^\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")


def _split_row(line: str) -> list[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [cell.strip() for cell in line.split("|")]


def _build_table(lines: list[str], styles: dict, width: float):
    rows = [_split_row(l) for l in lines if not _SEPARATOR_ROW.match(l.strip())]
    if not rows:
        return None

    cols = max(len(r) for r in rows)
    data = []
    for i, row in enumerate(rows):
        row = row + [""] * (cols - len(row))
        style = styles["cell_head"] if i == 0 else styles["cell"]
        data.append([Paragraph(_inline(c), style) for c in row])

    table = Table(data, colWidths=[width / cols] * cols, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), ACCENT),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d1d5db")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return table


# ------------------------------------------------------------------
# Footer with page numbers
# ------------------------------------------------------------------
def _footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(GREY)
    canvas.drawString(18 * mm, 10 * mm, "Generated by Plan My Trip")
    canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


# ------------------------------------------------------------------
# Public function
# ------------------------------------------------------------------
def build_trip_pdf(markdown_text: str, title: str = "Your Trip Plan", subtitle: str = "") -> bytes:
    """Convert markdown text to PDF and return the PDF as bytes."""
    styles = _build_styles()
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=16 * mm, bottomMargin=18 * mm,
        title=_safe_text(title), author="Plan My Trip",
    )
    width = doc.width

    story = [Paragraph(_inline(_safe_text(title)), styles["title"])]
    stamp = datetime.now().strftime("%d %b %Y, %H:%M")
    sub = f"{subtitle}  |  Created {stamp}" if subtitle else f"Created {stamp}"
    story.append(Paragraph(_inline(_safe_text(sub)), styles["subtitle"]))
    story.append(HRFlowable(width="100%", thickness=1.2, color=ACCENT, spaceAfter=8))

    lines = _safe_text(markdown_text or "").splitlines()
    i = 0
    while i < len(lines):
        raw = lines[i]
        line = raw.strip()

        # Blank line
        if not line:
            story.append(Spacer(1, 4))
            i += 1
            continue

        # Horizontal rule
        if re.fullmatch(r"[-*_]{3,}", line):
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#d1d5db"), spaceBefore=4, spaceAfter=4))
            i += 1
            continue

        # Table: gather all consecutive lines starting with "|"
        if line.startswith("|"):
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(lines[i])
                i += 1
            table = _build_table(block, styles, width)
            if table:
                story.append(table)
                story.append(Spacer(1, 8))
            continue

        # Headings
        heading = re.match(r"^(#{1,6})\s+(.*)$", line)
        if heading:
            level = len(heading.group(1))
            style = styles["h1"] if level <= 1 else styles["h2"] if level == 2 else styles["h3"]
            story.append(Paragraph(_inline(heading.group(2)), style))
            i += 1
            continue

        # Bullet list
        bullet = re.match(r"^[-*+]\s+(.*)$", line)
        if bullet:
            indent = len(raw) - len(raw.lstrip())
            style = ParagraphStyle("BulletIndented", parent=styles["bullet"], leftIndent=14 + min(indent, 8) * 3)
            story.append(Paragraph(_inline(bullet.group(1)), style, bulletText="\u2022"))
            i += 1
            continue

        # Numbered list
        numbered = re.match(r"^(\d+)[.)]\s+(.*)$", line)
        if numbered:
            story.append(Paragraph(_inline(numbered.group(2)), styles["bullet"], bulletText=f"{numbered.group(1)}."))
            i += 1
            continue

        # Normal paragraph
        story.append(Paragraph(_inline(line), styles["body"]))
        i += 1

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return buffer.getvalue()