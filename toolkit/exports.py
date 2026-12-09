"""PDF and CSV export helpers."""

from __future__ import annotations

import csv
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def _register_font():
    """Register a Unicode-capable font if Matplotlib ships one."""
    try:
        import matplotlib

        font_path = matplotlib.get_data_path() + "/fonts/ttf/DejaVuSans.ttf"
        pdfmetrics.registerFont(TTFont("EngineeringSans", font_path))
        return "EngineeringSans"
    except Exception:
        return "Helvetica"


FONT = _register_font()


def _styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="EngineeringTitle",
            fontName=FONT,
            fontSize=18,
            leading=23,
            textColor=colors.HexColor("#0F172A"),
            spaceAfter=5,
        )
    )
    styles.add(
        ParagraphStyle(
            name="EngineeringMeta",
            fontName=FONT,
            fontSize=8.5,
            leading=12,
            textColor=colors.HexColor("#64748B"),
        )
    )
    styles.add(
        ParagraphStyle(
            name="EngineeringHeading",
            fontName=FONT,
            fontSize=11,
            leading=15,
            textColor=colors.HexColor("#0F766E"),
            spaceBefore=9,
            spaceAfter=4,
        )
    )
    styles.add(
        ParagraphStyle(
            name="EngineeringBody",
            fontName=FONT,
            fontSize=9.5,
            leading=14,
            textColor=colors.HexColor("#1E293B"),
        )
    )
    return styles


def result_to_text(tool, inputs, result):
    """Build a plain-text result suitable for the clipboard."""
    lines = [
        tool.title,
        "=" * max(20, len(tool.title)),
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        f"Result: {result.summary}",
        "",
        "Calculated values",
    ]
    for label, value in result.rows:
        lines.append(f"  {label}: {value}")
    if result.steps:
        lines.append("")
        lines.append("Step-by-step")
        for index, step in enumerate(result.steps, start=1):
            lines.append(f"  {index}. {step}")
    if inputs:
        lines.append("")
        lines.append("Inputs")
        for label, value in inputs.items():
            lines.append(f"  {label}: {value}")
    if tool.formula:
        lines.append("")
        lines.append(f"Formula: {tool.formula}")
    if result.assumptions:
        lines.append("")
        lines.append(f"Assumptions: {result.assumptions}")
    return "\n".join(lines)


def export_result_pdf(path, tool, inputs, result):
    """Write the current result to a clean A4 PDF."""
    styles = _styles()
    document = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title=tool.title,
        author="Electronics Calculator",
    )
    story = [
        Paragraph(escape(tool.title), styles["EngineeringTitle"]),
        Paragraph(
            f"{escape(tool.category.title())} &nbsp;|&nbsp; Generated "
            f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            styles["EngineeringMeta"],
        ),
        Spacer(1, 8),
        Paragraph(escape(tool.description), styles["EngineeringBody"]),
        Spacer(1, 8),
        Paragraph("Result", styles["EngineeringHeading"]),
        Paragraph(escape(result.summary), styles["EngineeringBody"]),
    ]

    if result.rows:
        table_data = [
            [Paragraph("Quantity", styles["EngineeringBody"]), Paragraph("Value", styles["EngineeringBody"])]
        ]
        for label, value in result.rows:
            table_data.append(
                [Paragraph(escape(str(label)), styles["EngineeringBody"]), Paragraph(escape(str(value)), styles["EngineeringBody"])]
            )
        table = Table(table_data, colWidths=[75 * mm, 75 * mm])
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        story.extend([Spacer(1, 6), table])

    if result.steps:
        story.append(Paragraph("Step-by-step", styles["EngineeringHeading"]))
        for index, step in enumerate(result.steps, start=1):
            story.append(Paragraph(f"{index}. {escape(step)}", styles["EngineeringBody"]))
            story.append(Spacer(1, 2))

    if inputs:
        story.append(Paragraph("Inputs", styles["EngineeringHeading"]))
        input_rows = [
            [Paragraph("Field", styles["EngineeringBody"]), Paragraph("Entered value", styles["EngineeringBody"])]
        ]
        for label, value in inputs.items():
            input_rows.append(
                [Paragraph(escape(str(label)), styles["EngineeringBody"]), Paragraph(escape(str(value)), styles["EngineeringBody"])]
            )
        input_table = Table(input_rows, colWidths=[75 * mm, 75 * mm])
        input_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        story.extend([Spacer(1, 6), input_table])

    story.append(Paragraph("Formula", styles["EngineeringHeading"]))
    story.append(Paragraph(escape(tool.formula), styles["EngineeringBody"]))

    if result.assumptions:
        story.append(Paragraph("Assumptions and limits", styles["EngineeringHeading"]))
        story.append(Paragraph(escape(result.assumptions), styles["EngineeringBody"]))

    document.build(story)


def export_history_csv(path, history):
    """Export history rows to an Excel-friendly UTF-8 CSV."""
    with open(path, "w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle)
        writer.writerow(["timestamp", "calculator", "summary", "inputs"])
        for row in history:
            writer.writerow(
                [
                    row.get("created_at", ""),
                    row.get("title", ""),
                    row.get("summary", ""),
                    row.get("inputs_json", ""),
                ]
            )


__all__ = ["export_history_csv", "export_result_pdf", "result_to_text"]
