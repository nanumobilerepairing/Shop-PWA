import re
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.repair_job import RepairJob
from app.utils.datetime_utils import to_ist, utc_now

REF_PATTERN = re.compile(r"^NMR-(\d{4})-(\d{6})$")


def generate_repair_reference(db: Session, year: int | None = None) -> str:
    """
    Generate the next unique repair reference formatted as NMR-YYYY-NNNNNN.

    Must be called inside a database transaction; uniqueness is also enforced
    at the database constraint level so concurrent writes retry safely if needed.
    """
    ist_now = to_ist(utc_now())
    target_year = year or ist_now.year
    prefix = f"NMR-{target_year}-"

    max_ref = db.execute(
        select(func.max(RepairJob.repair_reference)).where(RepairJob.repair_reference.like(f"{prefix}%"))
    ).scalar_one_or_none()

    next_seq = 1
    if max_ref:
        match = REF_PATTERN.match(max_ref)
        if match:
            next_seq = int(match.group(2)) + 1

    return f"{prefix}{next_seq:06d}"
