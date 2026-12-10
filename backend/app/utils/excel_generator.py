import io
from typing import Any, Dict, List

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill


def generate_excel_bytes(
    title: str,
    shop_name: str,
    generated_at: str,
    date_range: str,
    summary_items: List[tuple[str, Any]],
    headers: List[str],
    rows: List[Dict[str, Any]],
) -> bytes:
    """Generate an Excel (.xlsx) workbook with branding header, summary, and tabular records."""
    wb = Workbook()
    ws = wb.active
    ws.title = title[:31] or "Report"

    header_font = Font(bold=True, size=14, color="192238")
    sub_font = Font(size=10, color="64748B")
    table_header_fill = PatternFill(start_color="F5B82E", end_color="F5B82E", fill_type="solid")
    table_header_font = Font(bold=True, color="192238")

    ws["A1"] = shop_name
    ws["A1"].font = header_font
    ws["A2"] = f"{title} | Range: {date_range} | Generated: {generated_at}"
    ws["A2"].font = sub_font

    current_row = 4
    if summary_items:
        ws.cell(row=current_row, column=1, value="Summary").font = Font(bold=True, color="192238")
        current_row += 1
        for label, value in summary_items:
            ws.cell(row=current_row, column=1, value=label)
            ws.cell(row=current_row, column=2, value=str(value))
            current_row += 1
        current_row += 1

    for col_idx, header in enumerate(headers, start=1):
        cell = ws.cell(row=current_row, column=col_idx, value=header)
        cell.fill = table_header_fill
        cell.font = table_header_font

    for row in rows:
        current_row += 1
        for col_idx, header in enumerate(headers, start=1):
            val = row.get(header, "")
            ws.cell(row=current_row, column=col_idx, value="" if val is None else str(val))

    for col in ws.columns:
        max_len = max((len(str(cell.value or "")) for cell in col), default=10)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 42)

    output = io.BytesIO()
    wb.save(output)
    return output.getvalue()
