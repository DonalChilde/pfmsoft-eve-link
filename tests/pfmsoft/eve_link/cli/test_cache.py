"""Tests for runtime cache administration commands."""

import json
from collections.abc import Callable
from pathlib import Path

import pytest
from diskcache_oxide import Cache
from typer import Context
from typer.testing import CliRunner

from pfmsoft.eve_link.cli import cache as cache_command
from pfmsoft.eve_link.configuration import (
    EveLinkSettings,
    LoggingSettings,
    SchedulerSettings,
)

runner = CliRunner()


def _settings(directory: Path) -> EveLinkSettings:
    return EveLinkSettings(
        application_directory=directory,
        scheduler=SchedulerSettings(),
        logging=LoggingSettings(),
    )


def _settings_getter(directory: Path) -> Callable[[Context], EveLinkSettings]:
    def get_settings(_ctx: Context) -> EveLinkSettings:
        return _settings(directory)

    return get_settings


def _seed(
    directory: Path, *, key: str, value: object, expire: float | None = None
) -> None:
    cache = Cache(directory, eviction_policy="none")
    cache.set(key, value, expire=expire)
    cache.close()


def _get(directory: Path, key: str) -> object | None:
    cache = Cache(directory, eviction_policy="none")
    value = cache.get(key)
    cache.close()
    return value


def test_status_reports_response_and_rate_store_metadata(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Status reports non-secret metadata for both runtime stores."""
    _seed(tmp_path / "http_cache", key="response", value="cached")
    monkeypatch.setattr(
        cache_command,
        "get_eve_link_settings_from_context",
        _settings_getter(tmp_path),
    )

    result = runner.invoke(cache_command.app, ["status", "--json"])

    assert result.exit_code == 0, result.stderr
    report = json.loads(result.stdout)
    assert [item["scope"] for item in report] == ["responses", "rate-limit"]
    assert report[0]["exists"] is True
    assert report[0]["entries"] == 1
    assert report[1]["exists"] is False
    assert report[1]["entries"] == 0


def test_clear_defaults_to_responses_and_supports_dry_run(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Default clear is safe to responses and dry-run makes no changes."""
    response_directory = tmp_path / "http_cache"
    rate_directory = tmp_path / "rate_limit"
    _seed(response_directory, key="response", value="cached")
    _seed(rate_directory, key="rate", value="reserved")
    monkeypatch.setattr(
        cache_command,
        "get_eve_link_settings_from_context",
        _settings_getter(tmp_path),
    )

    preview = runner.invoke(cache_command.app, ["clear", "--dry-run"])
    clear = runner.invoke(cache_command.app, ["clear", "--force"])

    assert preview.exit_code == 0
    assert "Dry run" in preview.stderr
    assert clear.exit_code == 0
    assert _get(response_directory, "response") is None
    assert _get(rate_directory, "rate") == "reserved"


def test_clear_rate_limit_requires_explicit_confirmation(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Rate-state clearing is gated unless force is explicit."""
    rate_directory = tmp_path / "rate_limit"
    _seed(rate_directory, key="rate", value="reserved")
    monkeypatch.setattr(
        cache_command,
        "get_eve_link_settings_from_context",
        _settings_getter(tmp_path),
    )

    declined = runner.invoke(
        cache_command.app, ["clear", "--scope", "rate-limit"], input="n\n"
    )
    assert declined.exit_code != 0
    assert _get(rate_directory, "rate") == "reserved"

    forced = runner.invoke(
        cache_command.app, ["clear", "--scope", "rate-limit", "--force"]
    )
    assert forced.exit_code == 0
    assert _get(rate_directory, "rate") is None


def test_expire_removes_only_expired_rows(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Expire reports and removes stale rows without clearing live entries."""
    response_directory = tmp_path / "http_cache"
    _seed(response_directory, key="expired", value="old", expire=-1)
    _seed(response_directory, key="live", value="new", expire=60)
    monkeypatch.setattr(
        cache_command,
        "get_eve_link_settings_from_context",
        _settings_getter(tmp_path),
    )

    result = runner.invoke(cache_command.app, ["expire"])

    assert result.exit_code == 0
    assert "Expired" in result.stdout
    assert _get(response_directory, "expired") is None
    assert _get(response_directory, "live") == "new"


def test_check_reports_healthy_store(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Check succeeds for a healthy response cache."""
    _seed(tmp_path / "http_cache", key="response", value="cached")
    monkeypatch.setattr(
        cache_command,
        "get_eve_link_settings_from_context",
        _settings_getter(tmp_path),
    )

    result = runner.invoke(cache_command.app, ["check"])

    assert result.exit_code == 0
    assert "healthy" in result.stdout.lower()


def test_check_requests_supports_correlated_json_output(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Request cache checks reuse schema validation and result envelopes."""
    schema_file = tmp_path / "schema.json"
    schema_file.write_text(
        json.dumps(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "paths": {
                    "/status/": {
                        "get": {
                            "operationId": "GetStatus",
                            "responses": {"200": {"description": "ok"}},
                        }
                    }
                },
            }
        ),
        encoding="utf-8",
    )
    request_file = tmp_path / "status.request.json"
    request_file.write_text(json.dumps({"operation_id": "GetStatus"}), encoding="utf-8")
    monkeypatch.setattr(
        cache_command,
        "get_eve_link_settings_from_context",
        _settings_getter(tmp_path),
    )

    result = runner.invoke(
        cache_command.app,
        [
            "check",
            "--from",
            str(request_file),
            "--schema",
            str(schema_file),
            "--indent",
            "2",
            "--quiet",
        ],
    )

    assert result.exit_code == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["input_index"] == 0
    assert report["request"] == {"operation_id": "GetStatus"}
    assert report["result"] == {
        "status": "cache-status",
        "cache_status": "not-cached",
    }


def test_check_requests_supports_jsonl(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Request cache checks preserve JSONL streaming and overwrite options."""
    schema_file = tmp_path / "schema.json"
    schema_file.write_text(
        json.dumps(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "paths": {
                    "/status/": {
                        "get": {
                            "operationId": "GetStatus",
                            "responses": {"200": {}},
                        }
                    }
                },
            }
        ),
        encoding="utf-8",
    )
    request_file = tmp_path / "status.requests.jsonl"
    request_file.write_text(
        '{"operation_id":"GetStatus"}\n{"operation_id":"GetStatus"}\n',
        encoding="utf-8",
    )
    output_file = tmp_path / "cache-status.jsonl"
    monkeypatch.setattr(
        cache_command,
        "get_eve_link_settings_from_context",
        _settings_getter(tmp_path),
    )

    result = runner.invoke(
        cache_command.app,
        [
            "check",
            "--from",
            str(request_file),
            "--to",
            str(output_file),
            "--schema",
            str(schema_file),
            "--quiet",
            "--overwrite",
        ],
    )

    assert result.exit_code == 0, result.stderr
    records = [
        json.loads(line)
        for line in output_file.read_text(encoding="utf-8").splitlines()
    ]
    assert [record["input_index"] for record in records] == [0, 1]
    assert [record["result"]["cache_status"] for record in records] == [
        "not-cached",
        "not-cached",
    ]
