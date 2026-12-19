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
"""Tests for the logging configuration helpers."""

import io
import logging
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

from pfmsoft.eve_link.snippets.log_config import (
    DeferredHandler,
    flush_deferred_handler,
    init_deferred_handler,
    setup_logging,
)


@pytest.fixture(autouse=True)
def restore_root_logger() -> Iterator[None]:
    """Keep logging configuration changes local to each test."""
    root_logger = logging.getLogger()
    original_level = root_logger.level
    original_handlers = root_logger.handlers[:]

    for handler in original_handlers:
        root_logger.removeHandler(handler)

    yield

    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
        handler.close()
    root_logger.setLevel(original_level)
    for handler in original_handlers:
        root_logger.addHandler(handler)


def test_setup_logging_routes_messages_by_level(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Route records according to the root and handler thresholds."""
    log_dir = tmp_path / "logs"

    setup_logging(log_dir=log_dir, log_level="DEBUG")
    logger = logging.getLogger("test.setup")
    logger.debug("debug message")
    logger.info("info message")
    logger.warning("warning message")
    logger.critical("critical message")

    rotating_log = (log_dir / "rotating.log").read_text(encoding="utf-8")
    warning_log = (log_dir / "rotating_warn.log").read_text(encoding="utf-8")
    console_output = capsys.readouterr().err

    assert "debug message" in rotating_log
    assert "info message" in rotating_log
    assert "warning message" in rotating_log
    assert "critical message" in rotating_log
    assert "debug message" not in warning_log
    assert "info message" not in warning_log
    assert "warning message" in warning_log
    assert "critical message" in warning_log
    assert "critical message" in console_output
    assert "warning message" not in console_output


def test_setup_logging_creates_log_directory(tmp_path: Path) -> None:
    """Create the requested log directory and configured files."""
    log_dir = tmp_path / "nested" / "logs"

    setup_logging(log_dir=log_dir)

    assert log_dir.is_dir()
    assert (log_dir / "rotating.log").is_file()
    assert (log_dir / "rotating_warn.log").is_file()


def test_setup_logging_applies_custom_root_level(
    tmp_path: Path,
) -> None:
    """Suppress records below the configured root threshold."""
    log_dir = tmp_path / "logs"

    setup_logging(log_dir=log_dir, log_level="ERROR")
    logger = logging.getLogger("test.level")
    logger.warning("warning message")
    logger.error("error message")

    log_text = (log_dir / "rotating.log").read_text(encoding="utf-8")
    assert "warning message" not in log_text
    assert "error message" in log_text


def test_init_deferred_handler_is_idempotent() -> None:
    """Install only one deferred handler for repeated initialization."""
    init_deferred_handler()
    init_deferred_handler()

    deferred_handlers = [
        handler
        for handler in logging.getLogger().handlers
        if isinstance(handler, DeferredHandler)
    ]
    assert len(deferred_handlers) == 1


def test_flush_deferred_handler_replays_accepted_records() -> None:
    """Replay buffered records through handlers that meet each threshold."""
    root_logger = logging.getLogger()
    all_output = io.StringIO()
    warning_output = io.StringIO()
    all_handler = logging.StreamHandler(all_output)
    all_handler.setLevel(logging.DEBUG)
    warning_handler = logging.StreamHandler(warning_output)
    warning_handler.setLevel(logging.WARNING)
    init_deferred_handler()

    logger = logging.getLogger("test.deferred")
    logger.info("buffered info")
    logger.warning("buffered warning")
    root_logger.addHandler(all_handler)
    root_logger.addHandler(warning_handler)
    flush_deferred_handler()

    assert all_output.getvalue().splitlines() == [
        "buffered info",
        "buffered warning",
    ]
    assert warning_output.getvalue().splitlines() == ["buffered warning"]
    assert not any(
        isinstance(handler, DeferredHandler) for handler in root_logger.handlers
    )


def test_setup_logging_preserves_deferred_records(
    tmp_path: Path,
) -> None:
    """Keep pre-configuration records so they can be flushed afterwards."""
    init_deferred_handler()
    logging.getLogger("test.before_setup").warning("before setup")

    setup_logging(log_dir=tmp_path)

    deferred_handlers = [
        handler
        for handler in logging.getLogger().handlers
        if isinstance(handler, DeferredHandler)
    ]
    assert len(deferred_handlers) == 1
    assert len(deferred_handlers[0].buffer) == 1

    flush_deferred_handler()

    assert "before setup" in (tmp_path / "rotating.log").read_text(encoding="utf-8")


def test_flush_deferred_handler_without_buffer_is_noop() -> None:
    """Allow repeated finalization when no deferred handler exists."""
    flush_deferred_handler()
    flush_deferred_handler()


if __name__ == "__main__":
    # Pass any extra CLI args (e.g., -v, -k) straight to pytest
    sys.exit(pytest.main([__file__, *sys.argv[1:]]))
