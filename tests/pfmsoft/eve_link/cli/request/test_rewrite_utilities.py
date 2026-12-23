"""Tests for rewrite UUID and sample utilities."""

import json
from pathlib import Path

from typer.testing import CliRunner

from pfmsoft.eve_link.cli.request.samples import app as samples_app

runner = CliRunner()


def test_samples_export_rewrite_payloads(tmp_path: Path) -> None:
    """Samples export rewrite request objects and support overwrite."""
    first = runner.invoke(
        samples_app,
        ["--to", str(tmp_path), "--indent", "2", "--overwrite"],
    )
    assert first.exit_code == 0
    get_status = tmp_path / "get-status.request.json"
    assert (
        json.loads(get_status.read_text(encoding="utf-8"))["operation_id"]
        == "GetStatus"
    )
    authenticated = json.loads(
        (tmp_path / "character-attributes-authenticated.request.json").read_text(
            encoding="utf-8"
        )
    )
    assert authenticated["operation_id"] == "GetCharactersCharacterIdAttributes"
    assert authenticated["authorization"]["character_id"] == 10000001
    assert authenticated["path_parameters"]["character_id"] == 10000001
    paginated = json.loads(
        (tmp_path / "market-types-x-pages.request.json").read_text(encoding="utf-8")
    )
    assert paginated["operation_id"] == "GetMarketsRegionIdTypes"
    assert paginated["path_parameters"]["region_id"] == 10000002
    assert "query_parameters" not in paginated
    names_post = json.loads(
        (tmp_path / "universe-names-post.request.json").read_text(encoding="utf-8")
    )
    assert names_post["operation_id"] == "PostUniverseNames"
    assert names_post["header_parameters"]["accept-language"] == "es"
    assert names_post["request_body"] == [34, 30000142]
    invalid = json.loads(
        (tmp_path / "market-history-validation-failure.request.json").read_text(
            encoding="utf-8"
        )
    )
    assert invalid["operation_id"] == "GetMarketsRegionIdHistory"
    assert invalid["query_parameters"]["type_id"] == "not-an-integer"
    batch = json.loads(
        (tmp_path / "market-history-three.request.json").read_text(encoding="utf-8")
    )
    assert len(batch) == 3
    jsonl = (tmp_path / "market-history-three.requests.jsonl").read_text(
        encoding="utf-8"
    )
    assert len([line for line in jsonl.splitlines() if line]) == 3

    second = runner.invoke(
        samples_app,
        ["--to", str(tmp_path), "--indent", "2"],
    )
    assert second.exit_code != 0
