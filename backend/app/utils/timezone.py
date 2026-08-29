"""Bangladesh timezone utilities (UTC+6 / Asia/Dhaka).

Centralized so audit logs, transaction timestamps, and date
helpers all stay consistent across the backend.
"""
from datetime import datetime, timezone, timedelta

# Bangladesh follows UTC+6 year-round (no DST).
BD_TZ = timezone(timedelta(hours=6), name="Asia/Dhaka")


def now_utc() -> datetime:
    """Current UTC time (timezone-aware)."""
    return datetime.now(timezone.utc)


def now_bd() -> datetime:
    """Current Bangladesh time (UTC+6, timezone-aware)."""
    return datetime.now(BD_TZ)


def to_bd(dt: datetime | None) -> datetime | None:
    """Convert any datetime (naive/aware) to BD time. Returns None if input is None."""
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(BD_TZ)


def bd_isoformat(dt: datetime | None) -> str | None:
    """ISO format string in BD timezone. Returns None if input is None."""
    bd = to_bd(dt)
    return bd.isoformat() if bd else None


def parse_iso(value: str | None) -> datetime | None:
    """Parse an ISO string into a timezone-aware datetime (UTC)."""
    if not value:
        return None
    try:
        s = str(value).replace("Z", "+00:00")
        dt = datetime.fromisoformat(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except Exception:
        return None
