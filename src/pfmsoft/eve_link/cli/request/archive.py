"""Private, incremental archives of CLI request results."""

import json
import os
import shutil
import tempfile
import zipfile
import zlib
from contextlib import ExitStack
from pathlib import Path
from typing import BinaryIO

import msgspec

from pfmsoft.eve_link.cli.helpers import check_output_destination
from pfmsoft.eve_link.models import EsiFailure, EsiInvalid, EsiResult

_ARCHIVE_ERRORS = (
    OSError,
    ValueError,
    TypeError,
    OverflowError,
    RuntimeError,
    zipfile.LargeZipFile,
    zlib.error,
)


class ResultArchive:
    """Stage results privately and publish a ZIP independently of normal output."""

    def __init__(
        self, *, source: Path, output: Path, destination: Path, overwrite: bool
    ) -> None:
        """Record the destinations without creating an archive."""
        self.source = source
        self.output = output
        self.destination = destination
        self.overwrite = overwrite
        self.error: Exception | None = None
        self.count = 0
        self.invalid_count = 0
        self.error_count = 0
        self._stack = ExitStack()
        self._results: BinaryIO | None = None

    def _open_results(self) -> BinaryIO:
        if self._results is None:
            self.destination.parent.mkdir(parents=True, exist_ok=True)
            self._results = self._stack.enter_context(
                tempfile.TemporaryFile(  # noqa: SIM115
                    mode="w+b", dir=self.destination.parent
                )
            )
            if os.name == "posix":
                os.fchmod(self._results.fileno(), 0o600)
        return self._results

    def write(self, result: EsiResult) -> None:
        """Record one result, disabling the archive after a staging failure."""
        if self.error is not None:
            return
        try:
            content = json.dumps(
                msgspec.to_builtins(result),
                ensure_ascii=False,
                separators=(",", ":"),
            ).encode("utf-8")
            self._open_results().write(content + b"\n")
        except _ARCHIVE_ERRORS as error:
            self.error = error
            return
        self.count += 1
        self.invalid_count += isinstance(result.result, EsiInvalid)
        self.error_count += isinstance(result.result, EsiFailure)

    def publish(self, *, partial: bool) -> bool:
        """Finalize and publish the archive; retain failures for reporting."""
        if self.error is not None or (partial and not self.count):
            return False
        temporary_path: Path | None = None
        try:
            results = self._open_results()
            results.flush()
            results.seek(0)
            member = "results.json" if self.count == 1 else "results.jsonl"
            manifest = {
                "version": 1,
                "status": "partial" if partial else "complete",
                "result_member": member,
                "result_count": self.count,
                "invalid_count": self.invalid_count,
                "error_count": self.error_count,
            }
            with tempfile.NamedTemporaryFile(
                mode="w+b",
                dir=self.destination.parent,
                prefix=f".{self.destination.name}.",
                suffix=".tmp",
                delete=False,
            ) as staged:
                temporary_path = Path(staged.name)
                if os.name == "posix":
                    os.fchmod(staged.fileno(), 0o600)
                with zipfile.ZipFile(
                    staged, mode="w", compression=zipfile.ZIP_DEFLATED
                ) as archive:
                    with archive.open(member, mode="w", force_zip64=True) as target:
                        shutil.copyfileobj(results, target)
                    archive.writestr(
                        "manifest.json",
                        json.dumps(manifest, separators=(",", ":")).encode("utf-8"),
                    )
            check_output_destination(
                source=self.source,
                destination=self.destination,
                overwrite=self.overwrite,
            )
            check_output_destination(
                source=self.output,
                destination=self.destination,
                overwrite=self.overwrite,
            )
            if self.overwrite:
                os.replace(temporary_path, self.destination)
            else:
                os.link(temporary_path, self.destination)
        except _ARCHIVE_ERRORS as error:
            self.error = error
            return False
        finally:
            if temporary_path is not None:
                try:
                    temporary_path.unlink(missing_ok=True)
                except OSError as error:
                    if self.error is None:
                        self.error = error
        return self.error is None

    def close(self) -> None:
        """Close temporary results, recording cleanup failures."""
        try:
            self._stack.close()
        except OSError as error:
            if self.error is None:
                self.error = error
