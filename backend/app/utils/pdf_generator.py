import io
import os
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Image as RLImage
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.utils.currency import to_money

_ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
_LOGO_PATH = _ASSETS_DIR / "nanu-logo.png"


def _fmt_rs(amount: Any) -> str:
    val = to_money(amount)
    return f"Rs. {val:,.2f}"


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


def generate_repair_bill_pdf(
    *,
    shop_name: str,
    shop_address: str,
    shop_phone: str,
    shop_email: str,
    shop_instagram: str,
    repair_reference: str,
    received_at: str,
    completed_at: str | None,
    repair_status: str,
    customer_name: str,
    customer_phone: str,
    customer_alternate_phone: str | None,
    customer_address: str | None,
    brand_name: str | None,
    model_name: str | None,
    imei_1: str | None,
    device_colour: str | None,
    services: List[Dict[str, Any]],
    estimated_amount: Any = None,
    total_amount: Any,
    net_paid: Any,
    total_refunds: Any,
    balance_due: Any,
    payment_status: str,
    payments: List[Dict[str, Any]],
    generated_at: str,
) -> bytes:
    """Generate a branded A4 PDF invoice/bill for a single customer repair job."""
    from xml.sax.saxutils import escape

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=28,
        rightMargin=28,
        topMargin=24,
        bottomMargin=24,
        title=f"Repair Bill - {repair_reference}",
        author=shop_name,
    )

    styles = getSampleStyleSheet()
    gold = colors.HexColor("#F5B82E")
    amber = colors.HexColor("#D97706")
    black = colors.HexColor("#0D0D0D")
    cream = colors.HexColor("#FFF8EB")
    soft_cream = colors.HexColor("#FFFDF7")
    border_col = colors.HexColor("#EADCC8")
    text_primary = colors.HexColor("#1F2937")
    text_muted = colors.HexColor("#6B7280")
    green = colors.HexColor("#16A34A")
    red = colors.HexColor("#DC2626")

    shop_title_style = ParagraphStyle(
        "BillShopTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=15,
        leading=18,
        textColor=black,
    )
    shop_tagline_style = ParagraphStyle(
        "BillShopTagline",
        parent=styles["Normal"],
        fontName="Helvetica-BoldOblique",
        fontSize=8.5,
        leading=11,
        textColor=amber,
    )
    shop_meta_style = ParagraphStyle(
        "BillShopMeta",
        parent=styles["Normal"],
        fontSize=8,
        leading=11,
        textColor=text_primary,
    )
    bill_badge_style = ParagraphStyle(
        "BillBadge",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9.5,
        leading=12,
        textColor=gold,
        alignment=1,
    )
    bill_meta_right = ParagraphStyle(
        "BillMetaRight",
        parent=styles["Normal"],
        fontSize=8.5,
        leading=12,
        textColor=text_primary,
        alignment=2,
    )
    section_head_style = ParagraphStyle(
        "BillSectionHead",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=11,
        textColor=black,
    )
    cell_style = ParagraphStyle(
        "BillCell",
        parent=styles["Normal"],
        fontSize=8.8,
        leading=12,
        textColor=text_primary,
    )
    cell_center = ParagraphStyle("BillCellCenter", parent=cell_style, alignment=1)
    cell_right = ParagraphStyle("BillCellRight", parent=cell_style, alignment=2)
    tbl_head = ParagraphStyle(
        "BillTblHead",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=11,
        textColor=black,
    )
    tbl_head_center = ParagraphStyle("BillTblHeadCenter", parent=tbl_head, alignment=1)
    tbl_head_right = ParagraphStyle("BillTblHeadRight", parent=tbl_head, alignment=2)
    muted_small = ParagraphStyle(
        "BillMutedSmall",
        parent=styles["Normal"],
        fontSize=7.5,
        leading=10.5,
        textColor=text_muted,
    )

    elements: List[Any] = []

    # 1. Top Header Banner (Logo + Shop Info left, Invoice Badge & Bill Metadata right)
    logo_cell: Any = ""
    if os.path.exists(_LOGO_PATH):
        logo_cell = RLImage(str(_LOGO_PATH), width=50, height=50)

    shop_info_para = Paragraph(
        f"<font size='12'><b>{escape(shop_name.upper())}</b></font><br/>"
        f"<font size='8' color='#D97706'><i>Fixing Phones, Restoring Trust</i></font><br/>"
        f"<font size='8' color='#374151'>{escape(shop_address)}<br/>"
        f"Phone: <b>{escape(shop_phone)}</b> &nbsp;|&nbsp; Email: {escape(shop_email)}<br/>"
        f"Instagram: {escape(shop_instagram)}</font>",
        shop_meta_style,
    )

    status_label = "Completed" if repair_status == "completed" else "In Progress"
    invoice_badge = Table(
        [[Paragraph("REPAIR BILL / INVOICE", bill_badge_style)]],
        colWidths=[152],
    )
    invoice_badge.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), black),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )

    meta_lines = (
        f"<b>Bill / Ref No.:</b> {escape(repair_reference)}<br/>"
        f"<b>Date:</b> {escape(received_at)}<br/>"
        f"<b>Repair Status:</b> <b>{escape(status_label)}</b>"
    )
    if completed_at:
        meta_lines += f"<br/><b>Completed:</b> {escape(completed_at)}"

    right_header_tbl = Table(
        [
            [invoice_badge],
            [Paragraph(meta_lines, bill_meta_right)],
        ],
        colWidths=[160],
    )
    right_header_tbl.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )

    banner_cols = [58, 313, 168] if logo_cell else [0, 371, 168]
    header_banner = Table(
        [[logo_cell, shop_info_para, right_header_tbl]],
        colWidths=banner_cols,
    )
    header_banner.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), cream),
                ("LINEABOVE", (0, 0), (-1, 0), 3.0, gold),
                ("LINEBELOW", (0, 0), (-1, 0), 1.0, border_col),
                ("BOX", (0, 0), (-1, -1), 0.6, border_col),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                ("LEFTPADDING", (0, 0), (0, 0), 10 if logo_cell else 0),
                ("RIGHTPADDING", (-1, 0), (-1, 0), 10),
                ("LEFTPADDING", (1, 0), (1, 0), 8),
            ]
        )
    )
    elements.append(header_banner)
    elements.append(Spacer(1, 12))

    # 2. Customer & Device Information Cards (Side-by-side)
    phone_line = escape(customer_phone or "")
    if customer_alternate_phone:
        phone_line += f" &nbsp;/&nbsp; {escape(customer_alternate_phone)}" if phone_line else escape(customer_alternate_phone)
    address_line = escape(customer_address) if customer_address else ""

    customer_card = Table(
        [
            [Paragraph("BILLED TO (CUSTOMER DETAILS)", section_head_style)],
            [
                Paragraph(
                    f"<b>Name:</b> {escape(customer_name or '')}<br/>"
                    f"<b>Mobile No.:</b> {phone_line}<br/>"
                    f"<b>Address:</b> {address_line}",
                    cell_style,
                )
            ],
        ],
        colWidths=[263],
    )
    customer_card.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, 0), cream),
                ("BACKGROUND", (0, 1), (0, 1), colors.white),
                ("BOX", (0, 0), (-1, -1), 0.6, border_col),
                ("LINEBELOW", (0, 0), (0, 0), 0.6, border_col),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
            ]
        )
    )

    brand_clean = (brand_name or "").strip()
    model_clean = (model_name or "").strip()
    if brand_clean and model_clean:
        if model_clean.lower().startswith(brand_clean.lower()):
            device_label = model_clean
        else:
            device_label = f"{brand_clean} {model_clean}"
    else:
        device_label = brand_clean or model_clean or ""
    device_card = Table(
        [
            [Paragraph("DEVICE DETAILS", section_head_style)],
            [
                Paragraph(
                    f"<b>Phone Model:</b> {escape(device_label)}<br/>"
                    f"<b>IMEI / Serial:</b> {escape(imei_1 or '')}<br/>"
                    f"<b>Device Colour:</b> {escape(device_colour or '')}",
                    cell_style,
                )
            ],
        ],
        colWidths=[263],
    )
    device_card.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, 0), cream),
                ("BACKGROUND", (0, 1), (0, 1), colors.white),
                ("BOX", (0, 0), (-1, -1), 0.6, border_col),
                ("LINEBELOW", (0, 0), (0, 0), 0.6, border_col),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
            ]
        )
    )

    cards_row = Table([[customer_card, "", device_card]], colWidths=[263, 13, 263])
    cards_row.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    elements.append(cards_row)
    elements.append(Spacer(1, 14))

    # 3. Itemized Services & Charges Table
    service_rows_data: List[List[Any]] = [
        [
            Paragraph("Sr.", tbl_head_center),
            Paragraph("Service / Particulars", tbl_head),
            Paragraph("Qty", tbl_head_center),
            Paragraph("Rate (Rs.)", tbl_head_right),
            Paragraph("Amount (Rs.)", tbl_head_right),
        ]
    ]

    services_subtotal = Decimal("0.00")
    if not services:
        service_rows_data.append(
            [
                Paragraph("1", cell_center),
                Paragraph("<b>Mobile Repair Service</b>", cell_style),
                Paragraph("1", cell_center),
                Paragraph(_fmt_rs(total_amount), cell_right),
                Paragraph(f"<b>{_fmt_rs(total_amount)}</b>", cell_right),
            ]
        )
        services_subtotal = to_money(total_amount)
    else:
        for idx, svc in enumerate(services, start=1):
            qty = int(svc.get("quantity") or 1)
            unit_price = to_money(svc.get("unit_price") or 0)
            line_total = to_money(unit_price * qty)
            services_subtotal += line_total

            svc_name = str(svc.get("name") or "Repair Service")
            svc_desc = str(svc.get("description") or "").strip()
            particulars_html = f"<b>{escape(svc_name)}</b>"
            if svc_desc and svc_desc.lower() != svc_name.lower():
                particulars_html += f"<br/><font size='7.5' color='#6B7280'>{escape(svc_desc)}</font>"

            service_rows_data.append(
                [
                    Paragraph(str(idx), cell_center),
                    Paragraph(particulars_html, cell_style),
                    Paragraph(str(qty), cell_center),
                    Paragraph(_fmt_rs(unit_price), cell_right),
                    Paragraph(f"<b>{_fmt_rs(line_total)}</b>", cell_right),
                ]
            )

    services_table = Table(
        service_rows_data,
        colWidths=[36, 273, 42, 92, 96],
        repeatRows=1,
    )
    services_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), gold),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("GRID", (0, 0), (-1, -1), 0.5, border_col),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, soft_cream]),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    elements.append(services_table)
    elements.append(Spacer(1, 14))

    # 4. Payment Receipts History (left) + Financial Summary Box (right)
    final_total = to_money(total_amount)
    paid_val = to_money(net_paid)
    refund_val = to_money(total_refunds)
    balance_val = to_money(balance_due)

    left_blocks: List[Any] = []
    if payments:
        pay_rows: List[List[Any]] = [
            [
                Paragraph("Date", tbl_head),
                Paragraph("Mode", tbl_head_center),
                Paragraph("Type", tbl_head_center),
                Paragraph("Amount", tbl_head_right),
            ]
        ]
        for p in payments:
            p_type = "Refund" if p.get("transaction_type") == "refund" else "Paid"
            p_mode = str(p.get("payment_method") or "cash").upper()
            pay_rows.append(
                [
                    Paragraph(escape(str(p.get("date") or "—")), muted_small),
                    Paragraph(escape(p_mode), ParagraphStyle("PayMode", parent=muted_small, alignment=1)),
                    Paragraph(escape(p_type), ParagraphStyle("PayType", parent=muted_small, alignment=1)),
                    Paragraph(_fmt_rs(p.get("amount")), ParagraphStyle("PayAmt", parent=muted_small, alignment=2)),
                ]
            )
        pay_tbl = Table(pay_rows, colWidths=[112, 48, 48, 76])
        pay_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), cream),
                    ("GRID", (0, 0), (-1, -1), 0.45, border_col),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                    ("LEFTPADDING", (0, 0), (-1, -1), 5),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        left_blocks.append([Paragraph("PAYMENT TRANSACTIONS", section_head_style)])
        left_blocks.append([pay_tbl])
    else:
        left_blocks.append([Paragraph("PAYMENT NOTES", section_head_style)])
        left_blocks.append(
            [
                Paragraph(
                    "No payment recorded against this repair yet. Payment can be made via Cash or UPI.",
                    muted_small,
                )
            ]
        )

    left_blocks.append(
        [
            Paragraph(
                "<b>Terms &amp; Care Note:</b><br/>"
                "• Please inspect your phone functionality &amp; parts at delivery.<br/>"
                "• All repairs handled with utmost care by Nanu Mobile Repairing.",
                muted_small,
            )
        ]
    )

    left_panel = Table(left_blocks, colWidths=[284])
    left_panel.setStyle(
        TableStyle(
            [
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )

    # Financial Summary Table on Right
    pay_status_map = {
        "paid": ("PAID", "#16A34A"),
        "partially_paid": ("PARTIALLY PAID", "#D97706"),
        "unpaid": ("UNPAID", "#DC2626"),
        "overpaid": ("REFUND DUE", "#D97706"),
    }
    pay_status_text, pay_status_color_hex = pay_status_map.get(
        payment_status, (str(payment_status).upper(), "#1F2937")
    )

    gross_subtotal = (
        services_subtotal
        if services_subtotal > Decimal("0.00")
        else to_money(estimated_amount if estimated_amount is not None else final_total)
    )

    summary_rows: List[List[Any]] = []
    if gross_subtotal != final_total and gross_subtotal > Decimal("0.00"):
        summary_rows.append(
            [
                Paragraph("Services Subtotal", cell_style),
                Paragraph(_fmt_rs(gross_subtotal), cell_right),
            ]
        )
        diff = to_money(final_total - gross_subtotal)
        adj_label = "Discount" if diff < Decimal("0.00") else "Additional Charge"
        adj_display = f"- {_fmt_rs(abs(diff))}" if diff < Decimal("0.00") else _fmt_rs(diff)
        summary_rows.append(
            [
                Paragraph(adj_label, cell_style),
                Paragraph(
                    f"<font color='#16A34A'><b>{adj_display}</b></font>" if diff < Decimal("0.00") else adj_display,
                    cell_right,
                ),
            ]
        )

    summary_rows.append(
        [
            Paragraph("<b>Total Bill Amount</b>", cell_style),
            Paragraph(f"<b>{_fmt_rs(final_total)}</b>", cell_right),
        ]
    )
    summary_rows.append(
        [
            Paragraph("Amount Paid", cell_style),
            Paragraph(
                f"<font color='#16A34A'><b>{_fmt_rs(paid_val)}</b></font>"
                if paid_val > Decimal("0.00")
                else _fmt_rs(paid_val),
                cell_right,
            ),
        ]
    )
    if refund_val > Decimal("0.00"):
        summary_rows.append(
            [
                Paragraph("Refunded", cell_style),
                Paragraph(_fmt_rs(refund_val), cell_right),
            ]
        )

    if balance_val < Decimal("0.00"):
        bal_label = "Refund Due"
        bal_color_hex = "#D97706"
        bal_val_str = _fmt_rs(abs(balance_val))
    elif balance_val == Decimal("0.00") and final_total > Decimal("0.00"):
        bal_label = "Balance Due"
        bal_color_hex = "#16A34A"
        bal_val_str = _fmt_rs(Decimal("0.00"))
    else:
        bal_label = "Balance Due"
        bal_color_hex = "#D97706" if balance_val > Decimal("0.00") else "#1F2937"
        bal_val_str = _fmt_rs(balance_val)

    summary_rows.append(
        [
            Paragraph(f"<b>{bal_label}</b>", cell_style),
            Paragraph(f"<font color='{bal_color_hex}'><b>{bal_val_str}</b></font>", cell_right),
        ]
    )
    summary_rows.append(
        [
            Paragraph("Payment Status", cell_style),
            Paragraph(f"<font color='{pay_status_color_hex}'><b>{escape(pay_status_text)}</b></font>", cell_right),
        ]
    )

    summary_box = Table(summary_rows, colWidths=[125, 115])
    bal_row_idx = len(summary_rows) - 2
    summary_box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.white),
                ("BACKGROUND", (0, bal_row_idx), (-1, bal_row_idx), cream),
                ("BOX", (0, 0), (-1, -1), 0.7, border_col),
                ("LINEBELOW", (0, 0), (-1, -2), 0.45, border_col),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )

    bottom_split = Table([[left_panel, "", summary_box]], colWidths=[284, 15, 240])
    bottom_split.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    elements.append(bottom_split)
    elements.append(Spacer(1, 22))

    # 5. Signature & Footer Bar
    footer_tbl = Table(
        [
            [
                Paragraph(
                    f"Generated on {escape(generated_at)} &nbsp;|&nbsp; Thank you for trusting <b>{escape(shop_name)}</b>!",
                    muted_small,
                ),
                Paragraph(
                    "<b>Authorised Signatory</b><br/><font size='7' color='#6B7280'>Nanu Mobile Repairing</font>",
                    ParagraphStyle("BillSign", parent=muted_small, alignment=2),
                ),
            ]
        ],
        colWidths=[359, 180],
    )
    footer_tbl.setStyle(
        TableStyle(
            [
                ("LINEABOVE", (0, 0), (-1, 0), 0.7, border_col),
                ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    elements.append(footer_tbl)

    doc.build(elements)
    return buffer.getvalue()
