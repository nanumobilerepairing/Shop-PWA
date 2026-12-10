from datetime import date, datetime, time, timezone
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")


def utc_now() -> datetime:
    """Return current UTC aware datetime."""
    return datetime.now(timezone.utc)


def to_ist(dt: datetime | None) -> datetime | None:
    """Convert an aware (or naive UTC) datetime into Asia/Kolkata timezone."""
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(IST)


def format_ist(dt: datetime | None) -> str:
    """Format a datetime for display in Asia/Kolkata timezone."""
    ist_dt = to_ist(dt)
    if ist_dt is None:
        return ""
    return ist_dt.strftime("%Y-%m-%d %H:%M:%S IST")


def ist_day_bounds_utc(target_date: date) -> tuple[datetime, datetime]:
    """Return UTC start and end datetimes corresponding to a calendar date in Asia/Kolkata."""
    start_ist = datetime.combine(target_date, time.min, tzinfo=IST)
    end_ist = datetime.combine(target_date, time.max, tzinfo=IST)
    return start_ist.astimezone(timezone.utc), end_ist.astimezone(timezone.utc)
