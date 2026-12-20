"""Tests for rewrite validate CLI adapter."""

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

import pfmsoft.eve_link.cli.request.validate as validate_command
from pfmsoft.eve_link.cli.request.validate import app
from pfmsoft.eve_link.configuration import (
    SETTINGS_KEY,
    EveLinkSettings,
    LoggingSettings,
    SchedulerSettings,
)
from pfmsoft.eve_link.protocols import HttpRequest, HttpResponse
from pfmsoft.eve_link.schema_provider import SchemaProvider

runner = CliRunner()


def test_validate_uses_supplied_schema_and_public_facade(tmp_path: Path) -> None:
    """Validation resolves operations from the selected schema file."""
    schema = tmp_path / "schema.json"
    schema.write_text(
        json.dumps(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "paths": {
                    "/universe/types/": {
                        "get": {
                            "operationId": "GetUniverseTypes",
                            "responses": {"200": {"description": "ok"}},
                        }
                    }
                },
            }
        ),
        encoding="utf-8",
    )
    settings = EveLinkSettings(
        application_directory=tmp_path,
        scheduler=SchedulerSettings(),
        logging=LoggingSettings(),
    )
    result = runner.invoke(
        app,
        ["--quiet", "--schema", str(schema)],
        input='{"operation_id":"GetUniverseTypes"}',
        obj={SETTINGS_KEY: settings},
    )

    assert result.exit_code == 0, result.stderr
    assert json.loads(result.stdout)["result"]["status"] == "valid"


def test_validate_accepts_valid_stdin_request(cli_settings: EveLinkSettings) -> None:
    """A valid rewrite request returns an EsiValid result."""
    result = runner.invoke(
        app,
        ["--quiet"],
        input='{"operation_id":"GetStatus"}',
        obj={SETTINGS_KEY: cli_settings},
    )

    assert result.exit_code == 0
    assert json.loads(result.stdout)["result"]["status"] == "valid"


@pytest.mark.parametrize("output_format", ["json", "jsonl"])
def test_validate_indent_applies_only_to_json(
    cli_settings: EveLinkSettings, output_format: str
) -> None:
    """Indent JSON documents while keeping JSONL records compact and single-line."""
    result = runner.invoke(
        app,
        ["--quiet", "--indent", "2", "--output-format", output_format],
        input='{"operation_id":"GetStatus"}',
        obj={SETTINGS_KEY: cli_settings},
    )

    assert result.exit_code == 0, result.stderr
    assert json.loads(result.stdout)["result"]["status"] == "valid"
    if output_format == "json":
        assert '\n  "input_index"' in result.stdout
    else:
        assert len(result.stdout.splitlines()) == 1
        assert '": ' not in result.stdout


def test_validate_selects_cached_date_and_preserves_submitted_request(
    cli_settings: EveLinkSettings,
) -> None:
    """The CLI date pins the default without rewriting request envelopes."""
    SchemaProvider(
        cache_directory=cli_settings.application_directory / "schema_cache"
    ).save_raw_schema(
        {
            "openapi": "3.1.0",
            "info": {"version": "2026-12-10"},
            "servers": [{"url": "https://esi.evetech.net"}],
            "paths": {
                "/new/": {
                    "get": {
                        "operationId": "GetNew",
                        "responses": {"200": {"description": "ok"}},
                    }
                }
            },
        }
    )
    result = runner.invoke(
        app,
        ["--quiet", "--date", "2026-11-19"],
        input='{"operation_id":"GetStatus"}',
        obj={SETTINGS_KEY: cli_settings},
    )

    assert result.exit_code == 0, result.stderr
    record = json.loads(result.stdout)
    assert record["result"]["status"] == "valid"
    assert record["request"] == {"operation_id": "GetStatus"}


def test_validate_rejects_missing_context_settings() -> None:
    """An embedded CLI without settings reports a clear initialization error."""
    result = runner.invoke(app, ["--quiet"], input='{"operation_id":"GetStatus"}')

    assert result.exit_code != 0
    assert "settings" in result.stderr.lower()


def test_validate_initializes_missing_schema_cache(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """First use fetches schema metadata before validating any requests."""
    settings = EveLinkSettings(
        application_directory=tmp_path,
        scheduler=SchedulerSettings(),
        logging=LoggingSettings(),
    )
    calls: list[str] = []
    closed = False

    class Transport:
        async def send(self, request: HttpRequest) -> HttpResponse:
            calls.append(request.url)
            if request.url.endswith("compatibility-dates"):
                return HttpResponse(
                    status=200, data={"compatibility_dates": ["2026-11-19"]}
                )
            return HttpResponse(
                status=200,
                data={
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
                },
            )

        async def close(self) -> None:
            nonlocal closed
            closed = True

    monkeypatch.setattr(
        validate_command, "HttpTransportAdapter", lambda **_: Transport()
    )
    result = runner.invoke(
        app,
        ["--quiet"],
        input='{"operation_id":"GetStatus"}',
        obj={SETTINGS_KEY: settings},
    )

    assert result.exit_code == 0, result.stderr
    assert json.loads(result.stdout)["result"]["status"] == "valid"
    assert len(calls) == 2
    assert closed


def test_validate_reports_invalid_request(cli_settings: EveLinkSettings) -> None:
    """Unknown operations return invalid results and a nonzero exit."""
    result = runner.invoke(
        app,
        ["--quiet"],
        input='{"operation_id":"Unknown"}',
        obj={SETTINGS_KEY: cli_settings},
    )

    assert result.exit_code != 0
    assert json.loads(result.stdout)["result"]["status"] == "invalid"


def test_validate_accepts_jsonl_and_rejects_mutual_selectors(
    tmp_path: Path, cli_settings: EveLinkSettings
) -> None:
    """JSONL input yields one result per line and schema/date are exclusive."""
    valid = runner.invoke(
        app,
        ["--quiet", "--output-format", "jsonl"],
        input='{"operation_id":"GetStatus"}\n{"operation_id":"Unknown"}\n',
        obj={SETTINGS_KEY: cli_settings},
    )
    assert valid.exit_code != 0
    records = [json.loads(line) for line in valid.stdout.splitlines()]
    assert [record["result"]["status"] for record in records] == ["valid", "invalid"]

    schema = tmp_path / "schema.json"
    schema.write_text("{}", encoding="utf-8")
    conflict = runner.invoke(
        app,
        ["--schema", str(schema), "--date", "2026-11-19"],
    )
    assert conflict.exit_code != 0
    assert "--schema and --date" in conflict.stderr
