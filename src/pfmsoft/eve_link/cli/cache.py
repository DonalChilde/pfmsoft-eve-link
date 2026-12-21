"""Inspect and maintain eve-link's runtime diskcache-oxide stores."""

import asyncio
import json
from contextlib import AsyncExitStack, aclosing
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Annotated, Literal, TextIO, cast

import typer
from diskcache_oxide import Cache
from pfmsoft.eve_auth_manager.settings import (
    SETTINGS_KEY as AUTH_MANAGER_SETTINGS_KEY,
)
from pfmsoft.eve_auth_manager.settings import EveAuthManagerSettings

from pfmsoft.eve_link import build_eve_link_user_agent
from pfmsoft.eve_link.api import EveLink
from pfmsoft.eve_link.auth import EveAuthManagerAdapter
from pfmsoft.eve_link.cli.helpers import (
    check_output_destination,
    get_eve_link_settings_from_context,
    output_stream,
)
from pfmsoft.eve_link.cli.request.input import (
    open_json_requests,
    select_input_format,
    stream_json_document,
    stream_jsonl_requests,
)
from pfmsoft.eve_link.cli.request.output import (
    ResultSummary,
    ResultWriter,
    consume_results,
    select_output_format,
)
from pfmsoft.eve_link.cli.request.services import select_cli_schemas
from pfmsoft.eve_link.configuration import EveLinkSettings
from pfmsoft.eve_link.http import DiskCacheBackend, HttpTransportAdapter
from pfmsoft.eve_link.snippets.markdown_tables import MarkdownTable

type CacheScope = Literal["responses", "rate-limit", "all"]

app = typer.Typer(
    name="cache",
    no_args_is_help=True,
    help="Inspect and maintain runtime response and rate-limit caches.",
)


@dataclass(frozen=True, slots=True)
class CacheStatus:
    """Non-secret cache metadata suitable for CLI output."""

    scope: str
    exists: bool
    path: str
    directory: str | None
    entries: int
    volume_bytes: int
    eviction_policy: str | None


def _cache_directories(settings: EveLinkSettings) -> dict[str, Path]:
    return {
        "responses": settings.application_directory / "http_cache",
        "rate-limit": settings.application_directory / "rate_limit",
    }


def _selected_scopes(scope: CacheScope) -> tuple[str, ...]:
    return ("responses", "rate-limit") if scope == "all" else (scope,)


def _contains_cache(directory: Path) -> bool:
    if not directory.exists():
        return False
    return any(directory.rglob("diskcache-oxide.sqlite"))


def _open(directory: Path) -> Cache:
    return Cache(
        str(directory),
        timeout=1.0,
        size_limit=None,
        eviction_policy="none",
        pickle=False,
        on_decode_error="raise",
        durable=False,
    )


def _render_status(
    statuses: list[CacheStatus], *, output_json: bool, indent: int | None
) -> str:
    if output_json:
        return json.dumps(
            [asdict(status) for status in statuses],
            ensure_ascii=False,
            indent=indent,
        )
    table = MarkdownTable(
        headers=[
            "Scope",
            "Exists",
            "Entries",
            "Volume Bytes",
            "Eviction",
            "Path",
        ]
    )
    for status in statuses:
        table.add_row(
            [
                status.scope,
                "yes" if status.exists else "no",
                status.entries,
                status.volume_bytes,
                status.eviction_policy or "",
                status.directory or status.path,
            ]
        )
    return table.render()


def _status(settings: EveLinkSettings, scope: CacheScope) -> list[CacheStatus]:
    directories = _cache_directories(settings)
    statuses: list[CacheStatus] = []
    for name in _selected_scopes(scope):
        path = directories[name]
        exists = _contains_cache(path)
        cache: Cache | None = None
        try:
            if exists:
                cache = _open(path)
                statuses.append(
                    CacheStatus(
                        scope=name,
                        exists=True,
                        path=str(path),
                        directory=cache.directory,
                        entries=len(cache),
                        volume_bytes=cache.volume(),
                        eviction_policy=cache.eviction_policy,
                    )
                )
            else:
                statuses.append(
                    CacheStatus(
                        scope=name,
                        exists=False,
                        path=str(path),
                        directory=None,
                        entries=0,
                        volume_bytes=0,
                        eviction_policy=None,
                    )
                )
        finally:
            if cache is not None:
                cache.close()
    return statuses


@app.command("status")
def status(
    ctx: typer.Context,
    scope: Annotated[
        CacheScope,
        typer.Option("--scope", help="Runtime cache scope to inspect."),
    ] = "all",
    output_json: Annotated[
        bool,
        typer.Option("--json", help="Emit machine-readable JSON."),
    ] = False,
    indent: Annotated[
        int | None,
        typer.Option(
            "--indent",
            help="JSON indentation with --json; use -1 for compact output.",
        ),
    ] = 2,
) -> None:
    """Report entry counts, volume, and storage metadata."""
    if indent == -1:
        indent = None
    settings = get_eve_link_settings_from_context(ctx)
    try:
        typer.echo(
            _render_status(
                _status(settings, scope),
                output_json=output_json,
                indent=indent,
            )
        )
    except Exception as error:
        typer.echo(f"Unable to inspect cache: {error}", err=True)
        raise typer.Exit(code=1) from error


@app.command("clear")
def clear(
    ctx: typer.Context,
    scope: Annotated[
        CacheScope,
        typer.Option("--scope", help="Runtime cache scope to clear."),
    ] = "responses",
    force: Annotated[
        bool,
        typer.Option("--force", help="Skip destructive-action confirmation."),
    ] = False,
    dry_run: Annotated[
        bool,
        typer.Option("--dry-run", help="Report the selected action without clearing."),
    ] = False,
) -> None:
    """Clear rebuildable responses or explicit rate-limit state."""
    settings = get_eve_link_settings_from_context(ctx)
    names = _selected_scopes(scope)
    if dry_run:
        typer.echo(
            f"Dry run: would clear {' and '.join(names)} cache scopes.",
            err=True,
        )
        return
    if not force:
        prompt = f"Clear {' and '.join(names)} cache scopes?"
        if "rate-limit" in names:
            prompt += (
                " This removes coordinated usage and may permit excess ESI traffic."
            )
        typer.confirm(prompt, default=False, abort=True, err=True)
    directories = _cache_directories(settings)
    total = 0
    try:
        for name in names:
            directory = directories[name]
            if not _contains_cache(directory):
                continue
            cache = _open(directory)
            try:
                total += cache.clear(timeout=10)
                cache.checkpoint(timeout=10)
            finally:
                cache.close()
    except Exception as error:
        typer.echo(f"Unable to clear cache: {error}", err=True)
        raise typer.Exit(code=1) from error
    typer.echo(f"Cleared {total} cache entries from {' and '.join(names)}.")


@app.command("expire")
def expire(
    ctx: typer.Context,
    scope: Annotated[
        CacheScope,
        typer.Option("--scope", help="Runtime cache scope to expire."),
    ] = "responses",
) -> None:
    """Remove expired rows without clearing live entries."""
    settings = get_eve_link_settings_from_context(ctx)
    directories = _cache_directories(settings)
    total = 0
    try:
        for name in _selected_scopes(scope):
            directory = directories[name]
            if not _contains_cache(directory):
                continue
            cache = _open(directory)
            try:
                total += cache.expire(timeout=10)
                cache.checkpoint(timeout=10)
            finally:
                cache.close()
    except Exception as error:
        typer.echo(f"Unable to expire cache entries: {error}", err=True)
        raise typer.Exit(code=1) from error
    typer.echo(f"Expired {total} cache entries.")


def _check_requests(
    *,
    ctx: typer.Context,
    file_in: Path,
    file_out: Path,
    schema_file: Path | None,
    compatibility_date: str | None,
    input_format: Literal["json", "jsonl"] | None,
    output_format: Literal["json", "jsonl"] | None,
    indent: int | None,
    overwrite: bool,
    quiet: bool,
) -> None:
    """Check one or more request cache states through the public facade."""
    if schema_file is not None and compatibility_date is not None:
        typer.echo("--schema and --date are mutually exclusive.", err=True)
        raise typer.Exit(code=1)
    try:
        check_output_destination(
            source=file_in, destination=file_out, overwrite=overwrite
        )
        selected_output_format = select_output_format(
            destination=file_out, output_format=output_format
        )
        selected_input_format = select_input_format(
            source=file_in, input_format=input_format
        )
    except (OSError, ValueError) as error:
        typer.echo(f"Unable to prepare input or output: {error}", err=True)
        raise typer.Exit(code=1) from error

    async def execute(stream: TextIO) -> ResultSummary:
        async with AsyncExitStack() as stack:
            if selected_input_format == "json":
                batch, source = await stack.enter_async_context(
                    open_json_requests(stream_json_document(file_in))
                )
            else:
                batch = True
                source = stream_jsonl_requests(file_in)
                await stack.enter_async_context(aclosing(source))
            writer = ResultWriter(
                stream=stream,
                output_format=selected_output_format,
                is_batch=batch,
                indent=indent,
            )
            settings = get_eve_link_settings_from_context(ctx)
            context_object: object = ctx.obj
            context_data = (
                cast(dict[object, object], context_object)
                if isinstance(context_object, dict)
                else {}
            )
            auth_settings = context_data.get(AUTH_MANAGER_SETTINGS_KEY)
            transport = HttpTransportAdapter(user_agent=build_eve_link_user_agent())
            cache = DiskCacheBackend(
                directory=settings.application_directory / "http_cache"
            )
            try:
                auth = (
                    EveAuthManagerAdapter(
                        database_path=auth_settings.authorization_database_path
                    )
                    if isinstance(auth_settings, EveAuthManagerSettings)
                    else None
                )
                selection = await select_cli_schemas(
                    settings=settings,
                    transport=transport,
                    schema_file=schema_file,
                    compatibility_date=compatibility_date,
                )
                async with EveLink(
                    settings=settings,
                    transport=transport,
                    cache=cache,
                    auth=auth,
                    schema_selection=selection,
                ) as eve_link:
                    job = eve_link.cache.check(source)
                    async with job:
                        summary = await consume_results(job, writer=writer)
            finally:
                await cache.close()
                await transport.close()
            writer.finish()
            return summary

    try:
        with output_stream(
            source=file_in, destination=file_out, overwrite=overwrite
        ) as stream:
            summary = asyncio.run(execute(stream))
    except KeyboardInterrupt:
        typer.echo("Cache check cancelled.", err=True)
        raise typer.Exit(code=130) from None
    except Exception as error:
        typer.echo(f"Unable to check request cache state: {error}", err=True)
        raise typer.Exit(code=1) from error
    if summary.cancelled:
        typer.echo("Cache check cancelled.", err=True)
        raise typer.Exit(code=130)
    if summary.error is not None:
        typer.echo(f"Unable to check request cache state: {summary.error}", err=True)
        raise typer.Exit(code=1)
    if not quiet:
        typer.echo(
            f"Checked cache state for {summary.valid_count} request(s).",
            err=True,
        )
    if summary.failed:
        noun = "check" if summary.failed == 1 else "checks"
        typer.echo(f"{summary.failed} request cache {noun} failed.", err=True)
        raise typer.Exit(code=1)


@app.command("check")
def check(
    ctx: typer.Context,
    file_in: Annotated[
        Path | None,
        typer.Option(
            "--from",
            allow_dash=True,
            help="Check request cache state from this JSON source.",
        ),
    ] = None,
    file_out: Annotated[
        Path,
        typer.Option(
            "--to",
            allow_dash=True,
            help="Write cache-check results here, or '-' for stdout.",
        ),
    ] = Path("-"),
    schema_file: Annotated[
        Path | None,
        typer.Option(
            "--schema",
            exists=True,
            file_okay=True,
            dir_okay=False,
            help="Use this local ESI OpenAPI schema; requires --from.",
        ),
    ] = None,
    compatibility_date: Annotated[
        str | None,
        typer.Option("--date", help="Restrict schema selection to this cached date."),
    ] = None,
    input_format: Annotated[
        Literal["json", "jsonl"] | None,
        typer.Option(
            "--input-format",
            case_sensitive=False,
            help="Request input format: json or jsonl.",
        ),
    ] = None,
    output_format: Annotated[
        Literal["json", "jsonl"] | None,
        typer.Option(
            "--output-format",
            case_sensitive=False,
            help="Cache-check result format: json or jsonl.",
        ),
    ] = None,
    indent: Annotated[
        int | None,
        typer.Option("--indent", help="Indent JSON output with this many spaces."),
    ] = None,
    overwrite: Annotated[
        bool,
        typer.Option("--overwrite", help="Replace an existing output file."),
    ] = False,
    quiet: Annotated[
        bool,
        typer.Option(
            "--quiet",
            help="With --from, suppress the request cache-check summary.",
        ),
    ] = False,
    scope: Annotated[
        CacheScope,
        typer.Option("--scope", help="Runtime cache scope to check."),
    ] = "responses",
    fix: Annotated[
        bool,
        typer.Option(
            "--fix",
            help="Repair reported issues; requires all cache workers to be stopped.",
        ),
    ] = False,
    force: Annotated[
        bool,
        typer.Option(
            "--force", help="Skip confirmation before repairing cache issues."
        ),
    ] = False,
) -> None:
    """Check cache integrity and optionally repair it."""
    if file_in is not None:
        if fix or force or scope != "responses":
            typer.echo(
                "--from cannot be combined with --fix, --force, or a non-default "
                "--scope.",
                err=True,
            )
            raise typer.Exit(code=1)
        _check_requests(
            ctx=ctx,
            file_in=file_in,
            file_out=file_out,
            schema_file=schema_file,
            compatibility_date=compatibility_date,
            input_format=input_format,
            output_format=output_format,
            indent=indent,
            overwrite=overwrite,
            quiet=quiet,
        )
        return
    if schema_file is not None or compatibility_date is not None:
        typer.echo("--schema and --date require --from.", err=True)
        raise typer.Exit(code=1)
    settings = get_eve_link_settings_from_context(ctx)
    directories = _cache_directories(settings)
    warnings_by_scope: dict[str, list[str]] = {}
    try:
        for name in _selected_scopes(scope):
            directory = directories[name]
            if not _contains_cache(directory):
                warnings_by_scope[name] = []
                continue
            cache = _open(directory)
            try:
                warnings = cache.check(fix=False)
                warnings_by_scope[name] = [str(warning.message) for warning in warnings]
            finally:
                cache.close()
        if fix and any(warnings_by_scope.values()):
            if not force:
                typer.confirm(
                    "Repair cache issues? Stop every process using these caches first.",
                    default=False,
                    abort=True,
                    err=True,
                )
            for name in _selected_scopes(scope):
                directory = directories[name]
                if not warnings_by_scope.get(name):
                    continue
                cache = _open(directory)
                try:
                    remaining = cache.check(fix=True)
                    warnings_by_scope[name] = [
                        str(warning.message) for warning in remaining
                    ]
                finally:
                    cache.close()
    except Exception as error:
        typer.echo(f"Unable to check cache: {error}", err=True)
        raise typer.Exit(code=1) from error

    remaining_count = sum(len(warnings) for warnings in warnings_by_scope.values())
    for name, warnings in warnings_by_scope.items():
        if not warnings:
            typer.echo(f"{name}: healthy")
        else:
            for warning in warnings:
                typer.echo(f"{name}: {warning}", err=True)
    if remaining_count:
        raise typer.Exit(code=1)
