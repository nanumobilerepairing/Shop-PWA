import io
from typing import Any, Dict, List

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generate_pdf_bytes(
    title: str,
    shop_name: str,
    shop_address: str,
    shop_phone: str,
    generated_at: str,
    date_range: str,
    summary_items: List[tuple[str, Any]],
    headers: List[str],
    rows: List[Dict[str, Any]],
) -> bytes:
    """Generate a branded PDF report using ReportLab."""
    buffer = io.BytesIO()
    pagesize = landscape(A4) if len(headers) > 6 else A4
    doc = SimpleDocTemplate(buffer, pagesize=pagesize, leftMargin=28, rightMargin=28, topMargin=28, bottomMargin=28)

    styles = getSampleStyleSheet()
    elements = [
        Paragraph(f"<b>{shop_name}</b>", styles["Title"]),
        Paragraph(f"{shop_address} | Phone: {shop_phone}", styles["Normal"]),
        Spacer(1, 8),
        Paragraph(f"<b>{title}</b>", styles["Heading2"]),
        Paragraph(f"Date Range: {date_range} &nbsp;&nbsp;|&nbsp;&nbsp; Generated: {generated_at}", styles["Normal"]),
        Spacer(1, 12),
    ]

    if summary_items:
        summary_data = [["Metric", "Value"]] + [[str(k), str(v)] for k, v in summary_items]
        summary_table = Table(summary_data, colWidths=[180, 180])
        summary_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#192238")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#EADCC8")),
                    ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#FFFAF0")),
                    ("PADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        elements.append(summary_table)
        elements.append(Spacer(1, 14))

    table_data = [headers] + [[str(row.get(h, "") or "") for h in headers] for row in rows]
    if len(table_data) == 1:
        table_data.append(["No records found for the selected criteria"] + [""] * (len(headers) - 1))

    report_table = Table(table_data, repeatRows=1)
    report_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F5B82E")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#192238")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#EADCC8")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#FFFAF0")]),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    elements.append(report_table)

    doc.build(elements)
    return buffer.getvalue()


def generate_customer_directory_pdf(
    shop_name: str,
    shop_address: str,
    shop_phone: str,
    shop_email: str,
    period_label: str,
    generated_at: str,
    rows: List[Dict[str, Any]],
) -> bytes:
    """Generate a printable A4 PDF table of customers filtered by month/year."""
    from xml.sax.saxutils import escape
    from reportlab.lib.styles import ParagraphStyle

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=28,
        rightMargin=28,
        topMargin=26,
        bottomMargin=26,
    )

    styles = getSampleStyleSheet()
    cell_style = ParagraphStyle(
        "NanuCell",
        parent=styles["Normal"],
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#1F2937"),
    )
    cell_center = ParagraphStyle(
        "NanuCellCenter",
        parent=cell_style,
        alignment=1,
    )
    header_style = ParagraphStyle(
        "NanuHeader",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#0D0D0D"),
    )
    header_center = ParagraphStyle(
        "NanuHeaderCenter",
        parent=header_style,
        alignment=1,
    )

    total_customers = len(rows)
    total_services = sum(int(r.get("services_count", 0) or 0) for r in rows)

    elements = [
        Paragraph(f"<b>{escape(shop_name)}</b>", styles["Title"]),
        Paragraph(
            f"{escape(shop_address)} | Phone: {escape(shop_phone)} | Email: {escape(shop_email)}",
            styles["Normal"],
        ),
        Spacer(1, 8),
        Paragraph("<b>Customer Directory Report</b>", styles["Heading2"]),
        Paragraph(
            f"Period: <b>{escape(period_label)}</b> &nbsp;&nbsp;|&nbsp;&nbsp; Generated: {escape(generated_at)}",
            styles["Normal"],
        ),
        Spacer(1, 10),
    ]

    summary_table = Table(
        [
            ["Total Customers", str(total_customers), "Total Services Taken", str(total_services)],
        ],
        colWidths=[125, 80, 145, 80],
    )
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#FFF8EB")),
                ("BACKGROUND", (2, 0), (2, 0), colors.HexColor("#FFF8EB")),
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#0D0D0D")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#EADCC8")),
                ("ALIGN", (1, 0), (1, 0), "CENTER"),
                ("ALIGN", (3, 0), (3, 0), "CENTER"),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(summary_table)
    elements.append(Spacer(1, 14))

    table_data = [
        [
            Paragraph("Sr. No.", header_center),
            Paragraph("Customer Name", header_style),
            Paragraph("Mobile No.", header_style),
            Paragraph("Address", header_style),
            Paragraph("Services Taken", header_center),
            Paragraph("Last Visited", header_center),
        ]
    ]

    if not rows:
        table_data.append(
            [
                Paragraph("No customers found for the selected month/year.", cell_style),
                "",
                "",
                "",
                "",
                "",
            ]
        )
    else:
        for idx, row in enumerate(rows, start=1):
            phone_html = escape(str(row.get("phone") or "—"))
            if row.get("alternate_phone"):
                phone_html += f"<br/><font size='7.5' color='#6B7280'>Alt: {escape(str(row['alternate_phone']))}</font>"
            table_data.append(
                [
                    Paragraph(str(idx), cell_center),
                    Paragraph(f"<b>{escape(str(row.get('full_name') or ''))}</b>", cell_style),
                    Paragraph(phone_html, cell_style),
                    Paragraph(escape(str(row.get("address") or "—")), cell_style),
                    Paragraph(str(row.get("services_count", 0)), cell_center),
                    Paragraph(escape(str(row.get("last_visited") or "—")), cell_center),
                ]
            )

    customer_table = Table(
        table_data,
        colWidths=[38, 122, 92, 141, 68, 78],
        repeatRows=1,
    )
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F5B82E")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#EADCC8")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#FFFDF7")]),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]
    if not rows:
        style_cmds.append(("SPAN", (0, 1), (-1, 1)))
    customer_table.setStyle(TableStyle(style_cmds))
    elements.append(customer_table)

    doc.build(elements)
    return buffer.getvalue()
