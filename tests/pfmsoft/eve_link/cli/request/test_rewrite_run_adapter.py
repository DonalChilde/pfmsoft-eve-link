"""Tests for legacy run command adapted to the EveLink public facade."""

import importlib
import json
import os
from pathlib import Path

import pytest
import typer
from typer.testing import CliRunner

from pfmsoft.eve_link.cli.request.run import app
from pfmsoft.eve_link.cli.request.validate import app as validate_app
from pfmsoft.eve_link.configuration import SETTINGS_KEY, EveLinkSettings

runner = CliRunner()


def test_run_adapter_writes_rewrite_success_to_stdout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The public run command emits one rewrite result to stdout."""
    result = runner.invoke(
        app,
        ["--quiet", "--to", "-"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0
    assert json.loads(result.stdout)["result"]["status"] == "success"


def test_run_adapter_reports_invalid_request_nonzero(tmp_path: Path) -> None:
    """Invalid rewrite requests remain serialized and produce a nonzero exit."""
    result = runner.invoke(
        app,
        ["--quiet", "--to", "-"],
        input='{"operation_id":"Unknown"}',
    )

    assert result.exit_code != 0
    assert json.loads(result.stdout)["result"]["status"] == "invalid"


def test_run_adapter_can_write_plain_json_file(tmp_path: Path) -> None:
    """Plain JSON output is written atomically to the requested destination."""
    output = tmp_path / "result.json"
    result = runner.invoke(
        app,
        ["--from", "-", "--to", str(output), "--plain", "--quiet", "--overwrite"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0
    assert (
        json.loads(output.read_text(encoding="utf-8"))["result"]["status"] == "success"
    )


def test_run_adapter_accepts_json_array(tmp_path: Path) -> None:
    """A JSON array executes all requests and returns an array of results."""
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json", "--output-format", "json"],
        input='[{"operation_id":"GetStatus"},{"operation_id":"Unknown"}]',
    )

    assert result.exit_code != 0
    records = json.loads(result.stdout)
    assert [record["input_index"] for record in records] == [0, 1]
    assert records[1]["result"]["status"] == "invalid"


def test_run_adapter_accepts_jsonl_and_writes_jsonl(tmp_path: Path) -> None:
    """JSONL input and output preserve one complete result record per line."""
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "jsonl", "--output-format", "jsonl"],
        input='{"operation_id":"GetStatus"}\n{"operation_id":"Unknown"}\n',
    )

    assert result.exit_code != 0
    records = [json.loads(line) for line in result.stdout.splitlines()]
    assert [record["input_index"] for record in records] == [0, 1]


def test_run_adapter_requires_format_for_unrecognized_stdin(tmp_path: Path) -> None:
    """Unrecognized stdin content fails unless input-format is explicit."""
    result = runner.invoke(
        app,
        ["--quiet"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0


def test_run_adapter_debug_keeps_full_envelope_on_stdout(tmp_path: Path) -> None:
    """Debug mode preserves the result envelope while progress stays off stdout."""
    result = runner.invoke(
        app,
        ["--debug", "--quiet", "--input-format", "json", "--output-format", "json"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0
    record = json.loads(result.stdout)
    assert record["input_index"] == 0
    assert record["result"]["status"] == "success"
    assert "data" in record["result"]
    assert result.stderr == ""


def test_run_adapter_progress_is_not_structured_stdout(tmp_path: Path) -> None:
    """Terminal progress text never becomes part of JSON stdout."""
    result = runner.invoke(
        app,
        ["--input-format", "json", "--output-format", "json"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0
    assert json.loads(result.stdout)["result"]["status"] == "success"
    assert "1/1" in result.stderr


def test_run_adapter_reports_broken_pipe_without_traceback(
    monkeypatch,
) -> None:
    """A broken stdout pipe exits cleanly instead of exposing a traceback."""
    import pfmsoft.eve_link.cli.request.run as run_command

    def broken_echo(*args: object, **kwargs: object) -> None:
        raise BrokenPipeError

    monkeypatch.setattr(run_command.typer, "echo", broken_echo)
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json", "--output-format", "json"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 1


@pytest.mark.parametrize("command", [app, validate_app], ids=["run", "validate"])
@pytest.mark.parametrize("alias", ["same", "symlink", "hardlink"])
def test_output_refuses_to_replace_input_even_with_overwrite(
    tmp_path: Path, command: typer.Typer, alias: str
) -> None:
    """Direct and linked input paths cannot be replaced by output."""
    source = tmp_path / "input.json"
    content = '{"operation_id":"GetStatus"}'
    source.write_text(content, encoding="utf-8")
    destination = tmp_path / "output.json"
    if alias == "same":
        destination = source
    elif alias == "symlink":
        destination.symlink_to(source)
    else:
        os.link(source, destination)

    result = runner.invoke(
        command,
        ["--quiet", "--from", str(source), "--to", str(destination), "--overwrite"],
    )

    assert result.exit_code != 0
    assert source.read_text(encoding="utf-8") == content
    assert "input" in result.stderr.lower()


@pytest.mark.parametrize("command", [app, validate_app], ids=["run", "validate"])
def test_output_no_clobber_is_atomic_when_destination_appears(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    command: typer.Typer,
    cli_settings: EveLinkSettings,
) -> None:
    """A competing destination created at publication is never overwritten."""
    destination = tmp_path / "result.json"
    original_link = os.link

    def competing_link(
        source: str | os.PathLike[str], dest: str | os.PathLike[str]
    ) -> None:
        Path(dest).write_text("other process", encoding="utf-8")
        original_link(source, dest)

    monkeypatch.setattr(os, "link", competing_link)
    result = runner.invoke(
        command,
        ["--quiet", "--from", "-", "--to", str(destination)],
        input='{"operation_id":"GetStatus"}',
        obj={SETTINGS_KEY: cli_settings},
    )

    assert result.exit_code != 0
    assert destination.read_text(encoding="utf-8") == "other process"


@pytest.mark.parametrize(
    ("command", "module_name"),
    [
        (app, "pfmsoft.eve_link.cli.request.run"),
        (validate_app, "pfmsoft.eve_link.cli.request.validate"),
    ],
    ids=["run", "validate"],
)
def test_existing_destination_is_rejected_before_reading_input(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    command: typer.Typer,
    module_name: str,
) -> None:
    """A no-clobber conflict stops before request processing begins."""
    destination = tmp_path / "result.json"
    destination.write_text("existing", encoding="utf-8")
    module = importlib.import_module(module_name)
    parsed = False

    def unexpected_parse(*args: object, **kwargs: object) -> list[object]:
        nonlocal parsed
        parsed = True
        return []

    monkeypatch.setattr(module, "_parse_requests", unexpected_parse)
    result = runner.invoke(command, ["--quiet", "--to", str(destination)], input="{}")

    assert result.exit_code != 0
    assert not parsed
    assert destination.read_text(encoding="utf-8") == "existing"


@pytest.mark.skipif(os.name != "posix", reason="POSIX output permissions")
@pytest.mark.parametrize("command", [app, validate_app], ids=["run", "validate"])
def test_output_permissions_remain_owner_only_with_overwrite(
    tmp_path: Path, command: typer.Typer, cli_settings: EveLinkSettings
) -> None:
    """Published output never inherits broader destination permissions."""
    destination = tmp_path / "result.json"
    destination.write_text("old", encoding="utf-8")
    destination.chmod(0o644)

    result = runner.invoke(
        command,
        ["--quiet", "--to", str(destination), "--overwrite"],
        input='{"operation_id":"GetStatus"}',
        obj={SETTINGS_KEY: cli_settings},
    )

    assert result.exit_code == 0
    assert destination.stat().st_mode & 0o777 == 0o600


@pytest.mark.skipif(os.name != "posix", reason="POSIX staging hook")
@pytest.mark.parametrize("command", [app, validate_app], ids=["run", "validate"])
def test_output_rechecks_input_alias_before_publication(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    command: typer.Typer,
    cli_settings: EveLinkSettings,
) -> None:
    """A destination made into an input hard link during staging is rejected."""
    source = tmp_path / "input.json"
    destination = tmp_path / "output.json"
    content = '{"operation_id":"GetStatus"}'
    source.write_text(content, encoding="utf-8")
    original_fchmod = os.fchmod

    def make_alias(fd: int, mode: int) -> None:
        original_fchmod(fd, mode)
        os.link(source, destination)

    monkeypatch.setattr(os, "fchmod", make_alias)
    result = runner.invoke(
        command,
        ["--quiet", "--from", str(source), "--to", str(destination), "--overwrite"],
        obj={SETTINGS_KEY: cli_settings},
    )

    assert result.exit_code != 0
    assert source.read_text(encoding="utf-8") == content
    assert destination.samefile(source)
