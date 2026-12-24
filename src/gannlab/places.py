"""Places and commonly used gold birth charts."""

from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

PLACES = {
    "New York": (40.7128, -74.0060, "America/New_York"),
    "London": (51.5074, -0.1278, "Europe/London"),
    "Colombo": (6.9271, 79.8612, "Asia/Colombo"),
    "Tokyo": (35.6762, 139.6503, "Asia/Tokyo"),
}

# There is no single agreed birth date for gold. These are the ones people use most.
GOLD_CHARTS = {
    "US gold futures start, 1974": ("1974-12-31 10:00", "New York"),
    "Dollar leaves gold, 1971": ("1971-08-15 21:00", "New York"),
    "Two-price market, 1968": ("1968-03-17 12:00", "New York"),
    "First London fix, 1919": ("1919-09-12 11:00", "London"),
}


def to_unix(text: str, zone: str = "UTC") -> float:
    """Read '2026-02-12' or '2026-02-12 08:00' as local time in `zone`."""
    moment = datetime.fromisoformat(text)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=ZoneInfo(zone))
    return moment.timestamp()
