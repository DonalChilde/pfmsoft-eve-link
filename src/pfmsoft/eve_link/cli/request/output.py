"""Incrementally serialize request results to a caller-owned text stream."""

import json
from pathlib import Path
from typing import Literal, TextIO

import msgspec
import typer

from pfmsoft.eve_link.models import EsiResult


def report_warnings(result: EsiResult) -> None:
    """Report each result warning on stderr, including in quiet mode."""
    if isinstance(result.warnings, list):
        for warning in result.warnings:
            typer.echo(f"Warning [{warning.code}]: {warning.message}", err=True)


def select_output_format(
    *, destination: Path, output_format: Literal["json", "jsonl"] | None
) -> Literal["json", "jsonl"]:
    """Resolve the output format without inferring ambiguous filenames."""
    if output_format is not None:
        return output_format
    if destination == Path("-") or destination.suffix.lower() == ".json":
        return "json"
    if destination.suffix.lower() == ".jsonl":
        return "jsonl"
    raise ValueError("Specify --output-format for this output filename")


class ResultWriter:
    """Write JSON or JSONL results without retaining completed responses."""

    def __init__(
        self,
        *,
        stream: TextIO,
        output_format: Literal["json", "jsonl"],
        is_batch: bool,
        indent: int | None,
    ) -> None:
        """Start the result document with its input-derived shape."""
        self._stream = stream
        self._output_format = output_format
        self._is_batch = is_batch
        self._indent = indent
        self._count = 0

    def write(self, result: EsiResult) -> None:
        """Serialize and flush one complete result."""
        if self._output_format == "jsonl":
            content = json.dumps(
                msgspec.to_builtins(result),
                ensure_ascii=False,
                separators=(",", ":"),
            )
            self._stream.write(content + "\n")
        else:
            if not self._is_batch and self._count:
                raise ValueError("A single input produced multiple results")
            content = json.dumps(
                msgspec.to_builtins(result),
                ensure_ascii=False,
                indent=self._indent,
            )
            if self._is_batch:
                if not self._count:
                    self._stream.write("[")
                else:
                    self._stream.write(",")
                if self._indent is None:
                    if self._count:
                        self._stream.write(" ")
                else:
                    padding = " " * max(self._indent, 0)
                    content = padding + content.replace("\n", "\n" + padding)
                    self._stream.write("\n")
            self._stream.write(content)
        self._count += 1
        self._stream.flush()

    def finish(self) -> None:
        """Close the document and flush the output."""
        if self._output_format == "json":
            if self._is_batch:
                if not self._count:
                    self._stream.write("[")
                if self._count and self._indent is not None:
                    self._stream.write("\n")
                self._stream.write("]")
            elif self._count != 1:
                raise ValueError("A single input did not produce a result")
            self._stream.write("\n")
        self._stream.flush()
