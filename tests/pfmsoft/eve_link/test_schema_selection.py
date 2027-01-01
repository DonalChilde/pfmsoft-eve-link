"""Tests for rewrite compatibility-date schema selection."""

from pathlib import Path

import pytest

from pfmsoft.eve_link.schema_selection import (
    SchemaSelection,
    SchemaSelectionError,
    select_schema_index,
    validate_compatibility_date,
)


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


def test_selection_reuses_pinned_snapshot_for_latest_and_exact() -> None:
    """Reloading a changed schema cannot alter an already pinned selection."""
    document = _schema("2026-11-19")
    loads: list[str] = []

    def loader(date: str) -> dict[str, object]:
        loads.append(date)
        return document

    selection = SchemaSelection(available_dates=("2026-11-19",), loader=loader)
    original = selection.select(None)
    document["paths"] = {"/status": {"get": {"operationId": "New", "responses": {}}}}

    assert selection.select("latest") is original
    assert selection.select("2026-11-19") is original
    assert "New" not in original.operations
    assert loads == ["2026-11-19"]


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


@pytest.mark.parametrize("value", [42, True, []])
def test_compatibility_date_rejects_non_strings(value: object) -> None:
    """Malformed programmatic selectors produce a schema-selection error."""
    with pytest.raises(SchemaSelectionError, match="ISO date"):
        validate_compatibility_date(value)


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
