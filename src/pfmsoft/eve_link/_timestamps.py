"""Conversions at UTC timestamp boundaries."""

from datetime import datetime

from whenever import Instant


def as_instant(value: object) -> Instant:
    """Convert an aware timestamp to an instant without losing string precision."""
    if isinstance(value, Instant):
        return value
    if isinstance(value, datetime):
        if value.utcoffset() is None:
            raise ValueError("timestamp must have a timezone")
        value = value.isoformat()
    if not isinstance(value, str):
        raise TypeError("timestamp must be an Instant, ISO string, or datetime")
    return Instant.parse_iso(value)


def receipt_instant(value: object) -> Instant:
    """Use a supplied receipt time or generate one when it is absent."""
    if value is None:
        return Instant.now()
    if not isinstance(value, (Instant, str, datetime)):
        raise TypeError("receipt timestamp must be an Instant, ISO string, or datetime")
    return as_instant(value)
