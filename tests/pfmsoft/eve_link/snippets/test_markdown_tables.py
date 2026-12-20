# /// script
# requires-python = ">=3.15"
# dependencies = [
#   "pytest>=9.2.0",
#   "pytest-cov>=7.1.0",
#   "ruff>=0.17.6",
# ]
# [tool.uv]
# exclude-newer = "1 week"
# ///
"""Tests for Markdown table escaping, building, and rendering."""

import sys
from collections.abc import Callable
from typing import cast

import pytest

from pfmsoft.eve_link.snippets import markdown_tables
from pfmsoft.eve_link.snippets.markdown_tables import (
    Align,
    MarkdownTable,
)

_escape = cast(Callable[[str, str], str], vars(markdown_tables)["_escape"])
_format_cell = cast(Callable[[object, str], str], vars(markdown_tables)["_format_cell"])
_pad = cast(Callable[[str, int, Align], str], vars(markdown_tables)["_pad"])
_separator_cell = cast(
    Callable[[int, Align], str], vars(markdown_tables)["_separator_cell"]
)


@pytest.mark.parametrize(
    ("text", "newline_replacement", "expected"),
    [
        ("plain", " ", "plain"),
        ("A | B", " ", r"A \| B"),
        ("one\ntwo", " ", "one two"),
        ("one\ntwo", "<br>", "one<br>two"),
    ],
)
def test_escape(text: str, newline_replacement: str, expected: str) -> None:
    """Verify pipes and newline characters are escaped in cell text."""
    assert _escape(text, newline_replacement) == expected


@pytest.mark.parametrize(
    ("value", "newline_replacement", "expected"),
    [
        (None, " ", ""),
        (12, " ", "12"),
        ("A | B", " ", r"A \| B"),
        ("one\ntwo", "<br>", "one<br>two"),
    ],
)
def test_format_cell(value: object, newline_replacement: str, expected: str) -> None:
    """Verify arbitrary cell values are converted and escaped for output."""
    assert _format_cell(value, newline_replacement) == expected


@pytest.mark.parametrize(
    ("width", "align", "expected"),
    [
        (1, Align.LEFT, "---"),
        (5, Align.LEFT, "-----"),
        (5, Align.RIGHT, "----:"),
        (5, Align.CENTER, ":---:"),
    ],
)
def test_separator_cell(width: int, align: Align, expected: str) -> None:
    """Verify separator cells use the requested alignment syntax."""
    assert _separator_cell(width, align) == expected


@pytest.mark.parametrize(
    ("align", "expected"),
    [
        (Align.LEFT, "x    "),
        (Align.RIGHT, "    x"),
        (Align.CENTER, "  x  "),
    ],
)
def test_pad(align: Align, expected: str) -> None:
    """Verify cell padding follows the requested alignment."""
    assert _pad("x", 5, align) == expected


def test_align_values() -> None:
    """Verify alignment enum values match Markdown keywords."""
    assert Align.LEFT.value == "left"
    assert Align.RIGHT.value == "right"
    assert Align.CENTER.value == "center"


def test_defaults_to_left_alignment() -> None:
    """Verify tables default to left alignment for every header."""
    table = MarkdownTable(headers=["Name", "Qty"])

    assert table.align == (Align.LEFT, Align.LEFT)
    assert table.rows == []


def test_rejects_mismatched_alignment_length() -> None:
    """Verify alignment sequences must contain one value per header."""
    with pytest.raises(ValueError, match=r"align length 1 != headers length 2"):
        MarkdownTable(headers=["Name", "Qty"], align=[Align.RIGHT])


def test_add_row() -> None:
    """Verify positional rows are appended to the table."""
    table = MarkdownTable(headers=["Name", "Qty"])

    table.add_row(["Widget", 12])

    assert table.rows == [["Widget", 12]]


def test_rejects_mismatched_row_length() -> None:
    """Verify positional rows must contain one value per header."""
    table = MarkdownTable(headers=["Name", "Qty"])

    with pytest.raises(ValueError, match=r"row length 1 != headers length 2"):
        table.add_row(["Widget"])


def test_add_row_dict_uses_header_order() -> None:
    """Verify mapping rows are emitted in header order."""
    table = MarkdownTable(headers=["Name", "Qty", "Notes"])

    table.add_row_dict({"Qty": 12, "Notes": "in stock", "Name": "Widget"})

    assert table.rows == [["Widget", 12, "in stock"]]


def test_add_row_dict_fills_missing_values_with_default() -> None:
    """Verify a default fills headers absent from a mapping row."""
    table = MarkdownTable(headers=["Name", "Qty", "Notes"])

    table.add_row_dict({"Name": "Gadget", "Qty": 3}, default="-")

    assert table.rows == [["Gadget", 3, "-"]]


def test_add_row_dict_rejects_unexpected_key() -> None:
    """Verify mapping rows reject keys that are not headers."""
    table = MarkdownTable(headers=["Name"])

    with pytest.raises(ValueError, match=r"row has unexpected keys: \['Extra'\]"):
        table.add_row_dict({"Name": "Widget", "Extra": True})


def test_add_row_dict_rejects_missing_key_without_default() -> None:
    """Verify mapping rows reject missing headers without a default."""
    table = MarkdownTable(headers=["Name", "Qty"])

    with pytest.raises(ValueError, match=r"row missing keys: \['Qty'\]"):
        table.add_row_dict({"Name": "Widget"})


def test_render_header_only_table() -> None:
    """Verify rendering a table without rows produces a valid header."""
    table = MarkdownTable(headers=["Name", "Qty"])

    assert table.render() == ("| Name | Qty |\n| ---- | --- |")


def test_render_pads_values_and_supports_all_alignments() -> None:
    """Verify rendering pads values and applies every alignment style."""
    table = MarkdownTable(
        headers=["Name", "Qty", "Notes"],
        align=[Align.LEFT, Align.RIGHT, Align.CENTER],
    )
    table.add_row(["A", 12, "ok"])
    table.add_row(["Long", 3, "x"])

    assert table.render() == (
        "| Name | Qty | Notes |\n"
        "| ---- | --: | :---: |\n"
        "| A    |  12 |   ok  |\n"
        "| Long |   3 |   x   |"
    )


def test_render_escapes_pipes_and_replaces_newlines() -> None:
    """Verify rendering escapes pipes and replaces newline characters."""
    table = MarkdownTable(
        headers=["Name", "Notes"],
        align=[Align.LEFT, Align.LEFT],
        newline_replacement="<br>",
    )
    table.add_row(["Gadget | Deluxe", "backordered\nships"])

    assert table.render() == (
        "| Name             | Notes                |\n"
        "| ---------------- | -------------------- |\n"
        "| Gadget \\| Deluxe | backordered<br>ships |"
    )


def test_render_converts_none_to_empty_string() -> None:
    """Verify None cell values render as empty strings."""
    table = MarkdownTable(headers=["Value"])
    table.add_row([None])

    assert table.render() == ("| Value |\n| ----- |\n|       |")


if __name__ == "__main__":
    # Pass any extra CLI args (e.g., -v, -k) straight to pytest
    sys.exit(pytest.main([__file__, *sys.argv[1:]]))
