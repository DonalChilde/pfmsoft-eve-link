"""Tests for rewrite compatibility-date schema selection."""

from pathlib import Path

import pytest

from pfmsoft.eve_link.schema_selection import SchemaSelectionError, select_schema_index


def _schema(date: str) -> dict[str, object]:
    return {
        "openapi": "3.1.0",
        "info": {"version": date},
        "paths": {},
    }


def test_selects_exact_and_latest_dates() -> None:
    """Exact dates remain pinned and latest selects the greatest advertised date."""
    schemas = {
        "2026-11-19": _schema("2026-11-19"),
        "2026-12-10": _schema("2026-12-10"),
    }

    exact = select_schema_index(
        "2026-11-19",
        available_dates=tuple(schemas),
        loader=lambda date: schemas[date],
    )
    latest = select_schema_index(
        "latest",
        available_dates=tuple(schemas),
        loader=lambda date: schemas[date],
    )

    assert exact.compatibility_date == "2026-11-19"
    assert latest.compatibility_date == "2026-12-10"


def test_missing_date_is_explicit() -> None:
    """Unavailable and malformed selectors do not fall back silently."""
    with pytest.raises(SchemaSelectionError, match="unavailable"):
        select_schema_index(
            "2025-01-01",
            available_dates=("2026-11-19",),
            loader=lambda date: _schema(date),
        )

    with pytest.raises(SchemaSelectionError, match="latest"):
        select_schema_index(
            "2026-11-19 ",
            available_dates=("2026-11-19",),
            loader=lambda date: _schema(date),
        )


def test_missing_schema_loader_reports_actionable_error(tmp_path: Path) -> None:
    """Loader failures identify the pinned compatibility date."""

    def missing(date: str) -> dict[str, object]:
        raise FileNotFoundError(f"missing {date}")

    with pytest.raises(SchemaSelectionError, match="2026-11-19"):
        select_schema_index(
            "2026-11-19",
            available_dates=("2026-11-19",),
            loader=missing,
        )
