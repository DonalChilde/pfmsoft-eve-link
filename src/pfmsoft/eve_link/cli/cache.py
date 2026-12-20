"""Inspect and maintain eve-link's runtime diskcache-oxide stores."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Annotated, Literal

import typer
from diskcache_oxide import Cache

from pfmsoft.eve_link.cli.helpers import get_eve_link_settings_from_context
from pfmsoft.eve_link.configuration import EveLinkSettings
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
        typer.Option("--indent", help="JSON indentation; use -1 for compact output."),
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


@app.command("check")
def check(
    ctx: typer.Context,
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
        typer.Option("--force", help="Skip repair confirmation."),
    ] = False,
) -> None:
    """Check cache integrity and optionally repair it."""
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
