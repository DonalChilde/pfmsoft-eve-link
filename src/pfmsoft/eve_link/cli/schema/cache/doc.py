"""Generate markdown documentation from a cached ESI schema."""

from pathlib import Path
from typing import Annotated

import typer

from pfmsoft.eve_link.cli.helpers import get_eve_link_settings_from_context
from pfmsoft.eve_link.schema.cache.schema_cache_disk import SchemaCacheManager
from pfmsoft.eve_link.schema.schema_report import generate_esi_schema_markdown_report

app = typer.Typer(no_args_is_help=True)


@app.command(
    name="doc",
    help="Generate markdown documentation from a cached ESI schema.",
)
def doc_cache(
    ctx: typer.Context,
    compatibility_date: Annotated[
        str,
        typer.Option(
            "--date",
            metavar="YYYY-MM-DD",
            help="Compatibility date (YYYY-MM-DD) of the cached schema to document.",
        ),
    ],
    file_out: Annotated[
        Path,
        typer.Option(
            "--to",
            help="Output markdown file path. Use - for stdout.",
            allow_dash=True,
            dir_okay=True,
        ),
    ] = Path("-"),
    overwrite: Annotated[
        bool,
        typer.Option(
            "--overwrite",
            help="Overwrite output file if it already exists.",
        ),
    ] = False,
    plain: Annotated[
        bool,
        typer.Option(
            "--plain",
            help="Display the output in plain text instead of Rich Markdown.",
        ),
    ] = False,
    quiet: Annotated[
        bool,
        typer.Option(
            "--quiet",
            help="Suppress status output.",
        ),
    ] = False,
) -> None:
    """Generate markdown documentation from a cached ESI schema.

    The schema is loaded from the local cache by its compatibility date. The generated
    markdown includes version metadata, TOC grouped by tag, and a per-operation section
    that covers summary, parameters, request body, response schema, and extension fields.

    Examples:
        Print docs to stdout:
            eve-link schema cache doc --date 2026-06-09

        Save docs to a directory (auto-named):
            eve-link schema cache doc --date 2026-06-09 --to ./docs/

        Save docs to a specific file:
            eve-link schema cache doc --date 2026-06-09 --to ./docs/esi.md
    """
    # ctx is an invisible typer context parameter — not documented in help.
    settings = get_eve_link_settings_from_context(ctx)
    manager = SchemaCacheManager(
        cache_directory=settings.application_directory / "schema_cache"
    )

    try:
        available_dates = [entry.compatibility_date for entry in manager.list_entries()]
        if compatibility_date not in available_dates:
            typer.echo(
                f"No cached schema found for {compatibility_date}. "
                f"Available dates are {available_dates}",
                err=True,
            )
            raise typer.Exit(code=1)
        esi_schema = manager.load(compatibility_date=compatibility_date)
    except typer.Exit:
        raise
    except FileNotFoundError as e:
        typer.echo(
            f"No cached schema found for {compatibility_date}.",
            err=True,
        )
        raise typer.Exit(code=1) from e
    except Exception as e:
        typer.echo(f"Failed to load cached schema - {e}", err=True)
        raise typer.Exit(code=1) from e

    markdown_doc = generate_esi_schema_markdown_report(schema=esi_schema)

    if file_out == Path("-"):
        typer.echo(markdown_doc)
        raise typer.Exit()

    if file_out.suffix == ".md":
        file_path = file_out
    else:
        default_file_name = f"schema_docs_{compatibility_date}.md"
        file_path = file_out / default_file_name

    try:
        if file_path.exists() and not overwrite:
            raise typer.Exit(code=1)
        import tempfile

        file_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=file_path.parent,
                prefix=f".{file_path.name}.",
                suffix=".tmp",
                delete=False,
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)
                temporary_file.write(markdown_doc)
            temporary_path.replace(file_path)
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)
    except Exception as e:
        typer.echo(f"Failed to save output file - {e}", err=True)
        raise typer.Exit(code=1) from e

    if not quiet:
        typer.echo(f"Markdown documentation saved to {file_path}", err=True)
