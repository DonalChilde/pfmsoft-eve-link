"""Export example rewrite request objects to JSON files in a specified directory."""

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
    """Export bundled example rewrite request payloads to JSON files.

    This command writes one or more example request payloads that can be edited and
    used with request validate and request run commands.
    """
    import json

    samples = {
        "get-status.request.json": {
            "operation_id": "GetStatus",
        },
        "market-history.request.json": {
            "operation_id": "GetMarketsRegionIdHistory",
            "path_parameters": {"region_id": 10000002},
            "query_parameters": {"type_id": 34},
        },
    }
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
    typer.echo(
        f"Exported rewrite example requests to {output_directory}",
        err=True,
    )
