"""Tests for rewrite schema fetch utility commands."""

from pathlib import Path
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from pfmsoft.eve_link import __url__, __version__
from pfmsoft.eve_link.cli.schema.cache import update as update_command
from pfmsoft.eve_link.cli.schema.util import fetch as fetch_command
from pfmsoft.eve_link.cli.schema.util import fetch_changelog as changelog_command
from pfmsoft.eve_link.cli.schema.util import fetch_dates as dates_command

runner = CliRunner()


class _Transport:
    def __init__(self, response: object) -> None:
        self.response = response


def test_refresh_identifies_eve_link(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Schema refresh uses the same complete application identity."""

    class Client:
        def __init__(self, **kwargs: object) -> None:
            assert kwargs["user_agent"] == f"eve-link/{__version__} ({__url__})"

        async def close(self) -> None:
            pass

    class Provider:
        def __init__(self, **kwargs: object) -> None:
            pass

        async def refresh(self, transport: object) -> tuple[str, ...]:
            return ()

    def settings(ctx: object) -> SimpleNamespace:
        return SimpleNamespace(application_directory=tmp_path)

    monkeypatch.setattr(
        update_command,
        "get_eve_link_settings_from_context",
        settings,
    )
    monkeypatch.setattr(update_command, "HttpTransportAdapter", Client)
    monkeypatch.setattr(update_command, "SchemaProvider", Provider)
    result = runner.invoke(update_command.app, ["--quiet"])
    assert result.exit_code == 0, result.exception


def test_fetch_dates_stdout(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fetch compatibility dates through the protocol transport."""

    class Client:
        def __init__(self, **kwargs: object) -> None:
            assert kwargs["user_agent"] == f"eve-link/{__version__} ({__url__})"

        async def send(self, request: object):
            from pfmsoft.eve_link.protocols import HttpResponse

            return HttpResponse(
                status=200,
                data={"compatibility_dates": ["2026-11-19"]},
                headers={},
            )

        async def close(self) -> None:
            return None

    monkeypatch.setattr(dates_command, "HttpTransportAdapter", Client)
    result = runner.invoke(dates_command.app, ["--quiet", "--plain"])
    assert result.exit_code == 0
    assert "2026-11-19" in result.stdout


def test_fetch_schema_stdout(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fetch a raw/esi_schema JSON response to stdout."""

    class Client:
        def __init__(self, **kwargs: object) -> None:
            assert kwargs["user_agent"] == f"eve-link/{__version__} ({__url__})"

        async def send(self, request: object):
            from pfmsoft.eve_link.protocols import HttpResponse

            return HttpResponse(
                status=200,
                data={
                    "openapi": "3.1.0",
                    "info": {"version": "2026-11-19"},
                    "servers": [{"url": "https://esi.evetech.net"}],
                    "paths": {},
                },
                headers={},
            )

        async def close(self) -> None:
            return None

    monkeypatch.setattr(fetch_command, "HttpTransportAdapter", Client)
    result = runner.invoke(
        fetch_command.app,
        ["--date", "2026-11-19", "--format", "unaltered", "--quiet", "--plain"],
    )
    assert result.exit_code == 0
    assert "2026-11-19" in result.stdout


def test_fetch_changelog_file_output(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Fetch changelog JSON and save it atomically."""

    class Client:
        def __init__(self, **kwargs: object) -> None:
            assert kwargs["user_agent"] == f"eve-link/{__version__} ({__url__})"

        async def send(self, request: object):
            from pfmsoft.eve_link.protocols import HttpResponse

            return HttpResponse(
                status=200,
                data={"changes": []},
                headers={},
            )

        async def close(self) -> None:
            return None

    monkeypatch.setattr(changelog_command, "HttpTransportAdapter", Client)
    output = tmp_path / "changelog.json"
    result = runner.invoke(
        changelog_command.app,
        ["--to", str(output), "--indent", "-1", "--quiet"],
    )
    assert result.exit_code == 0
    assert '"changes"' in output.read_text(encoding="utf-8")
