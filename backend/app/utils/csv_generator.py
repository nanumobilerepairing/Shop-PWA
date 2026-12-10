import csv
import io
from typing import Any, Dict, List


def generate_csv_bytes(headers: List[str], rows: List[Dict[str, Any]]) -> bytes:
    """Serialize report rows to UTF-8 CSV bytes."""
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=headers, extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        writer.writerow({h: row.get(h, "") for h in headers})
    return buffer.getvalue().encode("utf-8-sig")
