"""Export example request objects to JSON files in a specified directory."""

from pathlib import Path
from typing import Annotated

import typer

app = typer.Typer(no_args_is_help=True)


@app.command(name="samples", help="Export example request payload files.")
def export(
    output_directory: Annotated[
        Path,
        typer.Option(
            "--to", help="Directory where example request JSON files are written."
        ),
    ],
    indent: Annotated[
        int | None,
        typer.Option("--indent", help="Number of spaces for JSON indentation."),
    ] = 2,
    overwrite: Annotated[
        bool,
        typer.Option("--overwrite", help="Overwrite existing files if they exist."),
    ] = False,
):
    """Export bundled example request payloads to JSON files.

    Includes single requests, a JSON batch, a JSONL stream, an intentionally
    invalid request, and an authenticated request with placeholder identity.
    Edit these as needed and use them with `eve-link validate` or `eve-link run`.
    """
    import json

    samples: dict[str, dict[str, object]] = {
        "get-status.request.json": {
            "operation_id": "GetStatus",
        },
        "market-history.request.json": {
            "operation_id": "GetMarketsRegionIdHistory",
            "path_parameters": {"region_id": 10000002},
            "query_parameters": {"type_id": 34},
        },
        "market-history-validation-failure.request.json": {
            "operation_id": "GetMarketsRegionIdHistory",
            "path_parameters": {"region_id": 10000002},
            "query_parameters": {"type_id": "not-an-integer"},
        },
        "character-attributes-authenticated.request.json": {
            "operation_id": "GetCharactersCharacterIdAttributes",
            "compatibility_date": "latest",
            "authorization": {
                "credential_name": "eve-link",
                "character_id": 10000001,
            },
            "path_parameters": {"character_id": 10000001},
        },
        "market-types-x-pages.request.json": {
            "operation_id": "GetMarketsRegionIdTypes",
            "compatibility_date": None,
            "path_parameters": {"region_id": 10000002},
        },
        "universe-names-post.request.json": {
            "operation_id": "PostUniverseNames",
            "header_parameters": {"accept-language": "es"},
            "request_body": [34, 30000142],
        },
        "compatibility-date-omitted.request.json": {
            "operation_id": "GetStatus",
        },
        "compatibility-date-null.request.json": {
            "operation_id": "GetStatus",
            "compatibility_date": None,
        },
        "compatibility-date-latest.request.json": {
            "operation_id": "GetStatus",
            "compatibility_date": "latest",
        },
    }
    market_history_batch: list[dict[str, object]] = [
        {
            "operation_id": "GetMarketsRegionIdHistory",
            "path_parameters": {"region_id": 10000002},
            "query_parameters": {"type_id": 34},
        },
        {
            "operation_id": "GetMarketsRegionIdHistory",
            "path_parameters": {"region_id": 10000002},
            "query_parameters": {"type_id": 35},
        },
        {
            "operation_id": "GetMarketsRegionIdHistory",
            "path_parameters": {"region_id": 10000002},
            "query_parameters": {"type_id": 36},
        },
    ]
    batch_destination = output_directory / "market-history-three.request.json"
    jsonl_destination = output_directory / "market-history-three.requests.jsonl"
    output_directory.mkdir(parents=True, exist_ok=True)
    for name, payload in samples.items():
        destination = output_directory / name
        if destination.exists() and not overwrite:
            typer.echo(
                f"Refusing to overwrite existing output: {destination}",
                err=True,
            )
            raise typer.Exit(code=1)
        destination.write_text(
            json.dumps(payload, indent=indent),
            encoding="utf-8",
        )
    for destination, content in (
        (
            batch_destination,
            json.dumps(market_history_batch, indent=indent),
        ),
        (
            jsonl_destination,
            "\n".join(
                json.dumps(payload, ensure_ascii=False)
                for payload in market_history_batch
            ),
        ),
    ):
        if destination.exists() and not overwrite:
            typer.echo(
                f"Refusing to overwrite existing output: {destination}",
                err=True,
            )
            raise typer.Exit(code=1)
        destination.write_text(content, encoding="utf-8")
    typer.echo(
        f"Exported example requests to {output_directory}",
        err=True,
    )
