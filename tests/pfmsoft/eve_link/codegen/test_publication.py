"""Tests for safe publication of generated packages."""

import os
import sys
from pathlib import Path

import pytest

from pfmsoft.eve_link.codegen import publication
from pfmsoft.eve_link.codegen.generator import GeneratedPackage
from pfmsoft.eve_link.codegen.publication import PublicationError, publish_package


def _package(*, source: str = "VALUE = 1\n") -> GeneratedPackage:
    return GeneratedPackage(
        package_name="generated",
        files={"__init__.py": source, "models/__init__.py": ""},
    )


def test_publish_complete_package(tmp_path: Path) -> None:
    """Publish the complete staged package without temporary files."""
    destination = publish_package(package=_package(), parent=tmp_path)
    assert (destination / "__init__.py").read_text() == "VALUE = 1\n"
    assert (destination / "models" / "__init__.py").is_file()
    assert list(tmp_path.iterdir()) == [destination]


def test_publish_creates_missing_parent_directories(tmp_path: Path) -> None:
    """Create the output parent and missing ancestors before publishing."""
    parent = tmp_path / "new" / "output"
    destination = publish_package(package=_package(), parent=parent)
    assert destination == parent / "generated"
    assert (destination / "__init__.py").read_text() == "VALUE = 1\n"
    assert list(parent.iterdir()) == [destination]


def test_publish_reports_parent_creation_failure(tmp_path: Path) -> None:
    """Report an existing file that prevents creation of the output parent."""
    blocking_file = tmp_path / "file"
    blocking_file.write_text("unchanged")
    with pytest.raises(PublicationError, match="output parent"):
        publish_package(package=_package(), parent=blocking_file / "output")
    assert blocking_file.read_text() == "unchanged"


def test_failed_publication_leaves_created_parent(tmp_path: Path) -> None:
    """Keep newly created directories if generated Python cannot compile."""
    parent = tmp_path / "new" / "output"
    with pytest.raises(PublicationError, match="syntax"):
        publish_package(package=_package(source="invalid syntax !"), parent=parent)
    assert parent.is_dir()
    assert list(parent.iterdir()) == []


def test_publish_rejects_existing_directory(tmp_path: Path) -> None:
    """Keep an existing package untouched without overwrite."""
    destination = tmp_path / "generated"
    destination.mkdir()
    (destination / "old.txt").write_text("old")
    with pytest.raises(PublicationError, match="exist"):
        publish_package(package=_package(), parent=tmp_path)
    assert (destination / "old.txt").read_text() == "old"


def test_publish_refuses_concurrent_destination(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Do not replace an empty directory created immediately before publication."""
    original = publication._rename_noreplace

    def race(source: Path, destination: Path) -> None:
        destination.mkdir()
        original(source, destination)

    monkeypatch.setattr(publication, "_rename_noreplace", race)
    with pytest.raises(PublicationError, match="exist"):
        publish_package(package=_package(), parent=tmp_path)
    assert (tmp_path / "generated").is_dir()
    assert list((tmp_path / "generated").iterdir()) == []


def test_overwrite_replaces_whole_package(tmp_path: Path) -> None:
    """Replace the old package, including files absent from the new version."""
    destination = tmp_path / "generated"
    destination.mkdir()
    (destination / "old.txt").write_text("old")
    assert publish_package(package=_package(), parent=tmp_path, overwrite=True) == (
        destination
    )
    assert not (destination / "old.txt").exists()
    assert (destination / "__init__.py").is_file()
    assert list(tmp_path.iterdir()) == [destination]


def test_validation_failure_keeps_existing_package(tmp_path: Path) -> None:
    """Validate all Python before touching an existing destination."""
    destination = tmp_path / "generated"
    destination.mkdir()
    (destination / "old.txt").write_text("old")
    with pytest.raises(PublicationError, match="syntax"):
        publish_package(
            package=_package(source="not valid python !"),
            parent=tmp_path,
            overwrite=True,
        )
    assert (destination / "old.txt").read_text() == "old"
    assert list(tmp_path.iterdir()) == [destination]


def test_publish_failure_restores_backup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Restore the old directory if publishing the staged package fails."""
    destination = tmp_path / "generated"
    destination.mkdir()
    (destination / "old.txt").write_text("old")
    original = publication._rename_noreplace

    def fail_publish(source: Path, target: Path) -> None:
        if source.name.startswith(".generated.stage-"):
            raise OSError("publication failed")
        original(source, target)

    monkeypatch.setattr(publication, "_rename_noreplace", fail_publish)
    with pytest.raises(PublicationError, match="publication failed"):
        publish_package(package=_package(), parent=tmp_path, overwrite=True)
    assert (destination / "old.txt").read_text() == "old"
    assert list(tmp_path.iterdir()) == [destination]


def test_restore_failure_reports_backup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Preserve and identify the backup when restoration also fails."""
    destination = tmp_path / "generated"
    destination.mkdir()
    (destination / "old.txt").write_text("old")
    original = publication._rename_noreplace

    def fail_publish_and_restore(source: Path, target: Path) -> None:
        if target == destination:
            raise OSError("destination unavailable")
        original(source, target)

    monkeypatch.setattr(publication, "_rename_noreplace", fail_publish_and_restore)
    with pytest.raises(PublicationError, match="backup") as error:
        publish_package(package=_package(), parent=tmp_path, overwrite=True)
    backups = list(tmp_path.glob(".generated.backup-*"))
    assert len(backups) == 1
    assert str(backups[0]) in str(error.value)
    assert (backups[0] / "old.txt").read_text() == "old"
    assert not destination.exists()


def test_restore_never_clobbers_a_concurrent_destination(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Keep both the concurrent directory and the old package for recovery."""
    destination = tmp_path / "generated"
    destination.mkdir()
    (destination / "old.txt").write_text("old")
    original = publication._rename_noreplace

    def race(source: Path, target: Path) -> None:
        if source.name.startswith(".generated.stage-"):
            target.mkdir()
            (target / "new-owner.txt").write_text("other")
        original(source, target)

    monkeypatch.setattr(publication, "_rename_noreplace", race)
    with pytest.raises(PublicationError, match="Restore failed") as error:
        publish_package(package=_package(), parent=tmp_path, overwrite=True)
    backup = next(tmp_path.glob(".generated.backup-*"))
    assert str(backup) in str(error.value)
    assert (backup / "old.txt").read_text() == "old"
    assert (destination / "new-owner.txt").read_text() == "other"


@pytest.mark.skipif(os.name == "nt", reason="Symlink creation may require privileges")
def test_overwrite_rejects_symlink_destination(tmp_path: Path) -> None:
    """Do not treat a symlink as a package directory during replacement."""
    target = tmp_path / "target"
    target.mkdir()
    (target / "old.txt").write_text("old")
    (tmp_path / "generated").symlink_to(target, target_is_directory=True)
    with pytest.raises(PublicationError, match="regular directory"):
        publish_package(package=_package(), parent=tmp_path, overwrite=True)
    assert (target / "old.txt").read_text() == "old"
    assert (tmp_path / "generated").is_symlink()


def test_backup_cleanup_failure_reports_published_package(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Report partial success and the retained backup if its removal fails."""
    destination = tmp_path / "generated"
    destination.mkdir()
    (destination / "old.txt").write_text("old")
    original = publication.shutil.rmtree

    def fail_backup_removal(path: Path) -> None:
        if path.name.startswith(".generated.backup-"):
            raise OSError("backup cleanup failed")
        original(path)

    monkeypatch.setattr(publication.shutil, "rmtree", fail_backup_removal)
    with pytest.raises(PublicationError, match="backup") as error:
        publish_package(package=_package(), parent=tmp_path, overwrite=True)
    backups = list(tmp_path.glob(".generated.backup-*"))
    assert len(backups) == 1
    assert str(backups[0]) in str(error.value)
    assert (backups[0] / "old.txt").read_text() == "old"
    assert (destination / "__init__.py").is_file()


def test_staging_cleanup_failure_reports_original_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Report the original error and the staging directory when cleanup fails."""

    def fail_cleanup(path: Path) -> None:
        raise OSError("cleanup blocked")

    monkeypatch.setattr(publication.shutil, "rmtree", fail_cleanup)
    with pytest.raises(PublicationError, match="cleanup blocked") as error:
        publish_package(package=_package(source="invalid syntax !"), parent=tmp_path)
    assert "syntax" in str(error.value)
    stage = next(tmp_path.glob(".generated.stage-*"))
    assert str(stage) in str(error.value)
    assert not (tmp_path / "generated").exists()


@pytest.mark.skipif(
    not sys.platform.startswith("linux"), reason="Linux renameat2 check"
)
def test_unsupported_no_replace_fails_without_publishing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Fail closed if the platform cannot supply a no-replace rename."""
    monkeypatch.setattr(publication.ctypes, "CDLL", lambda *args, **kwargs: object())
    with pytest.raises(PublicationError, match="unsupported"):
        publish_package(package=_package(), parent=tmp_path)
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("filename", ["../outside.py", "/outside.py"])
def test_publish_rejects_unsafe_generated_paths(tmp_path: Path, filename: str) -> None:
    """Never write generated files outside the temporary package."""
    package = GeneratedPackage(
        package_name="generated", files={"__init__.py": "", filename: "BAD = 1"}
    )
    with pytest.raises(PublicationError, match="path"):
        publish_package(package=package, parent=tmp_path)
    assert list(tmp_path.iterdir()) == []
