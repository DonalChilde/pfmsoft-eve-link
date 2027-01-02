"""Stage, validate, and publish generated Python packages."""

import ctypes
import errno
import keyword
import os
import shutil
import sys
import tempfile
import uuid
from pathlib import Path

from pfmsoft.eve_link.codegen.generator import GeneratedPackage

_AT_FDCWD = -100
_RENAME_NOREPLACE = 1


class PublicationError(RuntimeError):
    """A generated package could not be published or cleaned up safely."""


def _rename_noreplace(source: Path, destination: Path) -> None:
    if os.name == "nt":
        os.rename(source, destination)
        return
    if not sys.platform.startswith("linux"):
        raise OSError(errno.ENOTSUP, "No-replace directory rename is unsupported")
    libc = ctypes.CDLL(None, use_errno=True)
    renameat2 = getattr(libc, "renameat2", None)
    if renameat2 is None:
        raise OSError(errno.ENOTSUP, "No-replace directory rename is unsupported")
    result = renameat2(
        _AT_FDCWD,
        os.fsencode(source),
        _AT_FDCWD,
        os.fsencode(destination),
        _RENAME_NOREPLACE,
    )
    if result != 0:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error), str(destination))


def _validate_package(package: GeneratedPackage) -> None:
    if not package.package_name.isidentifier() or keyword.iskeyword(
        package.package_name
    ):
        raise PublicationError("Invalid generated package name")
    if "__init__.py" not in package.files:
        raise PublicationError("Generated package is missing __init__.py")
    for filename in package.files:
        path = Path(filename)
        if (
            bool(path.anchor)
            or not path.parts
            or any(part in {"..", "."} for part in path.parts)
            or path.suffix != ".py"
        ):
            raise PublicationError(f"Invalid generated file path: {filename}")


def _replace_package(*, stage: Path, destination: Path, overwrite: bool) -> None:
    backup: Path | None = None
    if os.path.lexists(destination):
        if not overwrite:
            raise PublicationError(f"Destination already exists: {destination}")
        if destination.is_symlink() or not destination.is_dir():
            raise PublicationError(
                f"Destination is not a regular directory: {destination}"
            )
        backup = destination.parent / f".{destination.name}.backup-{uuid.uuid4().hex}"
        _rename_noreplace(destination, backup)
    try:
        _rename_noreplace(stage, destination)
    except OSError as error:
        if backup is not None:
            try:
                _rename_noreplace(backup, destination)
            except OSError as restore_error:
                raise PublicationError(
                    f"Publication failed: {error}. Restore failed: {restore_error}. "
                    f"The previous package remains at {backup}; "
                    f"inspect {destination} before recovery."
                ) from error
        raise
    if backup is not None:
        try:
            shutil.rmtree(backup)
        except OSError as error:
            raise PublicationError(
                f"New package published at {destination}, but backup cleanup "
                f"failed: {error}. Backup at {backup} may be incomplete."
            ) from error


def publish_package(
    *, package: GeneratedPackage, parent: Path, overwrite: bool = False
) -> Path:
    """Create missing parent directories and publish with a recovery backup."""
    _validate_package(package)
    try:
        parent.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        raise PublicationError(
            f"Unable to create output parent {parent}: {error}"
        ) from error
    destination = parent / package.package_name
    if os.path.lexists(destination) and not overwrite:
        raise PublicationError(f"Destination already exists: {destination}")
    try:
        stage = Path(
            tempfile.mkdtemp(prefix=f".{package.package_name}.stage-", dir=parent)
        )
    except OSError as error:
        raise PublicationError(
            f"Unable to create staging directory: {error}"
        ) from error
    try:
        try:
            for filename, source in package.files.items():
                target = stage / filename
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(source, encoding="utf-8")
            for filename in package.files:
                try:
                    compile(
                        (stage / filename).read_text(encoding="utf-8"), filename, "exec"
                    )
                except SyntaxError as error:
                    raise PublicationError(
                        f"Invalid generated Python syntax in {filename}: {error.msg}"
                    ) from error
            _replace_package(stage=stage, destination=destination, overwrite=overwrite)
        except OSError as error:
            raise PublicationError(f"Unable to publish package: {error}") from error
    finally:
        if os.path.lexists(stage):
            previous = sys.exception()
            try:
                shutil.rmtree(stage)
            except OSError as error:
                detail = f" Earlier failure: {previous}." if previous else ""
                raise PublicationError(
                    f"Unable to remove staging directory {stage}: {error}.{detail}"
                ) from error
    return destination
