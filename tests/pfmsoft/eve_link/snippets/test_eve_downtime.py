# /// script
# requires-python = ">=3.15"
# dependencies = [
#   "pytest>=9.2.0",
#   "pytest-cov>=7.1.0",
#   "ruff>=0.17.6",
#   "whenever>=0.11.0",
# ]
# [tool.uv]
# exclude-newer = "1 week"
# ///

"""Tests for the EVE downtime date helpers."""

import sys
from typing import Any

import pytest
from whenever import Instant

from pfmsoft.eve_link.snippets import eve_downtime


def instant_proxy(now_text: str | None = None) -> type[object]:
    """Return an Instant proxy whose now() method uses a fixed time."""

    class ProxyInstant:
        """Construct Instants while providing a controllable now() method."""

        def __new__(cls, *args: Any, **kwargs: Any) -> Instant:
            """Construct an Instant from the supplied arguments."""
            return Instant(*args, **kwargs)

        @classmethod
        def now(cls) -> Instant:
            """Return the configured instant or fail when none was provided."""
            if now_text is None:
                raise AssertionError("Instant.now() was not given a fixed time")
            return Instant(now_text)

    return ProxyInstant


@pytest.mark.parametrize(
    ("instant_text", "previous_text", "next_text"),
    [
        (
            "2026-12-14T10:59:59Z",
            "2026-12-13T11:00:00Z",
            "2026-12-14T11:00:00Z",
        ),
        (
            "2026-12-14T11:00:00Z",
            "2026-12-14T11:00:00Z",
            "2026-12-15T11:00:00Z",
        ),
        (
            "2026-12-14T11:00:01Z",
            "2026-12-14T11:00:00Z",
            "2026-12-15T11:00:00Z",
        ),
        (
            "2026-01-01T00:00:00Z",
            "2025-12-31T11:00:00Z",
            "2026-01-01T11:00:00Z",
        ),
    ],
)
def test_downtime_bracket(
    instant_text: str, previous_text: str, next_text: str
) -> None:
    """Return adjacent downtimes for an instant before, at, or after downtime."""
    previous, next_downtime = eve_downtime.downtime_bracket(Instant(instant_text))

    assert previous == Instant(previous_text)
    assert next_downtime == Instant(next_text)


def test_previous_downtime_uses_supplied_instant() -> None:
    """Use the supplied instant when finding the previous downtime."""
    instant = Instant("2026-12-14T12:30:00Z")

    assert eve_downtime.previous_downtime(instant) == Instant("2026-12-14T11:00:00Z")


def test_next_downtime_uses_supplied_instant() -> None:
    """Use the supplied instant when finding the next downtime."""
    instant = Instant("2026-12-14T12:30:00Z")

    assert eve_downtime.next_downtime(instant) == Instant("2026-12-15T11:00:00Z")


def test_previous_downtime_defaults_to_now(monkeypatch: pytest.MonkeyPatch) -> None:
    """Use the current instant when no instant is supplied."""
    monkeypatch.setattr(
        eve_downtime,
        "Instant",
        instant_proxy("2026-12-14T10:30:00Z"),
    )

    assert eve_downtime.previous_downtime() == Instant("2026-12-13T11:00:00Z")


def test_next_downtime_defaults_to_now(monkeypatch: pytest.MonkeyPatch) -> None:
    """Use the current instant when no instant is supplied."""
    monkeypatch.setattr(
        eve_downtime,
        "Instant",
        instant_proxy("2026-12-14T10:30:00Z"),
    )

    assert eve_downtime.next_downtime() == Instant("2026-12-14T11:00:00Z")


@pytest.mark.parametrize(
    ("now_text", "expected_date"),
    [
        ("2026-12-14T10:30:00Z", "2026-12-12"),
        ("2026-12-14T11:00:00Z", "2026-12-13"),
        ("2026-12-14T12:30:00Z", "2026-12-13"),
    ],
)
def test_latest_schema_date(
    monkeypatch: pytest.MonkeyPatch, now_text: str, expected_date: str
) -> None:
    """Return the latest supported schema date relative to the current time."""
    monkeypatch.setattr(eve_downtime, "Instant", instant_proxy(now_text))

    assert eve_downtime.latest_schema_date() == expected_date


if __name__ == "__main__":
    # Pass any extra CLI args (e.g., -v, -k) straight to pytest
    sys.exit(pytest.main([__file__, *sys.argv[1:]]))
