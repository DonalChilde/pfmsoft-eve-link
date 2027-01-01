"""Tests for the EveLink run command adapter."""

import asyncio
import importlib
import json
import os
import subprocess
import sys
import textwrap
from collections.abc import AsyncIterator
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from functools import partial
from pathlib import Path
from typing import Protocol, cast

import pytest
import typer
from pfmsoft.eve_auth_manager.settings import EveAuthManagerSettings
from rich.console import Console
from rich.progress import Progress, TaskID
from typer.testing import CliRunner

import pfmsoft.eve_link.cli.request.run as run_command
from pfmsoft.eve_link import factory
from pfmsoft.eve_link.api import (
    EveLink,
    EveLinkJob,
    RequestBatchInput,
    RequestInput,
)
from pfmsoft.eve_link.cli.request.run import app
from pfmsoft.eve_link.cli.request.validate import app as validate_app
from pfmsoft.eve_link.http import CacheBackendError
from pfmsoft.eve_link.json_input import JsonDocumentEvent, JsonDocumentStart
from pfmsoft.eve_link.models import EsiResult, EsiWarning
from pfmsoft.eve_link.progress import ProgressSnapshot
from pfmsoft.eve_link.protocols import HttpRequest, HttpResponse
from pfmsoft.eve_link.rate_limit import GLOBAL_ERROR_LIMIT_BUCKET, RateLimitStateError
from pfmsoft.eve_link.request_decoding import (
    DecodedRequest,
    InvalidRequestRecord,
    decode_request_record,
)
from pfmsoft.eve_link.settings import SETTINGS_KEY, EveLinkSettings

runner = CliRunner()


class _Processor(Protocol):
    async def __call__(
        self,
        eve_link: EveLink,
        submitted: RequestInput,
        input_index: int,
        *,
        job: EveLinkJob,
    ) -> EsiResult: ...


class _NetworkTransport:
    def __init__(self) -> None:
        self.requests: list[HttpRequest] = []
        self.closed = False

    async def send(self, request: HttpRequest) -> HttpResponse:
        self.requests.append(request)
        return HttpResponse(status=200, data={"source": "network"})

    async def close(self) -> None:
        self.closed = True


@pytest.fixture(autouse=True)
def request_services(
    cli_settings: EveLinkSettings, monkeypatch: pytest.MonkeyPatch
) -> _NetworkTransport:
    """Provide app context and isolate the network boundary."""
    transport = _NetworkTransport()

    def transport_factory(**kwargs: object) -> _NetworkTransport:
        return transport

    monkeypatch.setattr(
        runner, "invoke", partial(runner.invoke, obj={SETTINGS_KEY: cli_settings})
    )
    monkeypatch.setattr(factory, "HttpTransportAdapter", transport_factory)
    return transport


def test_run_uses_selected_schema_and_real_transport_boundary(
    tmp_path: Path, request_services: _NetworkTransport
) -> None:
    """The response comes from the transport, with schema-resolved URL and date."""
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
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json", "--schema", str(schema)],
        input='{"operation_id":"GetUniverseTypes"}',
    )

    assert result.exit_code == 0, result.stderr
    assert json.loads(result.stdout)["result"]["data"] == {"source": "network"}
    assert len(request_services.requests) == 1
    request = request_services.requests[0]
    assert request.url.endswith("/universe/types/")
    assert request.headers["X-Compatibility-Date"] == "2026-11-19"
    assert request_services.closed


def test_run_reports_transport_http_failure(
    request_services: _NetworkTransport, monkeypatch: pytest.MonkeyPatch
) -> None:
    """HTTP failures are returned as errors, not fabricated successes."""

    async def fail(request: HttpRequest) -> HttpResponse:
        request_services.requests.append(request)
        return HttpResponse(status=400, data={"error": "bad request"})

    monkeypatch.setattr(request_services, "send", fail)
    result = runner.invoke(
        app, ["--quiet", "--input-format", "json"], input='{"operation_id":"GetStatus"}'
    )

    assert result.exit_code == 1
    assert json.loads(result.stdout)["result"]["error"]["http_status"] == 400
    assert request_services.closed


def test_run_reuses_response_cache_across_invocations(
    request_services: _NetworkTransport, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A fresh response is reused across separate CLI invocations."""

    async def send(request: HttpRequest) -> HttpResponse:
        request_services.requests.append(request)
        return HttpResponse(
            status=200,
            data={"source": "network"},
            headers={"cache-control": "max-age=60"},
        )

    monkeypatch.setattr(request_services, "send", send)
    options = ["--quiet", "--input-format", "json"]
    first = runner.invoke(app, options, input='{"operation_id":"GetStatus"}')
    second = runner.invoke(app, options, input='{"operation_id":"GetStatus"}')

    assert first.exit_code == 0, first.stderr
    assert second.exit_code == 0, second.stderr
    assert len(request_services.requests) == 1
    assert json.loads(second.stdout)["result"]["cache_status"] == "hit"


def test_run_reports_response_cache_open_failure(
    request_services: _NetworkTransport, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A response cache initialization failure cannot silently disable caching."""

    def fail_cache(**kwargs: object) -> None:
        raise OSError("cache unavailable")

    monkeypatch.setattr(factory, "DiskCacheBackend", fail_cache)
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 1
    assert "cache unavailable" in result.stderr
    assert not request_services.requests
    assert request_services.closed


def test_cli_reports_unavailable_rate_state_during_factory_construction(
    paged_schema: Path,
    request_services: _NetworkTransport,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """CLI composition requires its configured rate-state backend."""

    async def send(request: HttpRequest) -> HttpResponse:
        request_services.requests.append(request)
        return HttpResponse(
            status=200,
            data={"source": "network"},
            headers={"cache-control": "max-age=60"},
        )

    monkeypatch.setattr(request_services, "send", send)
    options = ["--quiet", "--input-format", "json"]
    first = runner.invoke(app, options, input='{"operation_id":"GetStatus"}')
    assert first.exit_code == 0, first.stderr

    def fail_state(**kwargs: object) -> None:
        raise RateLimitStateError("rate state unavailable")

    monkeypatch.setattr(factory, "PersistentRateLimitState", fail_state)
    cached = runner.invoke(app, options, input='{"operation_id":"GetStatus"}')
    uncached = runner.invoke(
        app,
        [*options, "--schema", str(paged_schema)],
        input='{"operation_id":"GetOrders"}',
    )
    assert cached.exit_code == 1
    assert "rate state unavailable" in cached.stdout + cached.stderr
    assert uncached.exit_code == 1
    assert "rate state unavailable" in uncached.stdout + uncached.stderr
    assert len(request_services.requests) == 1


def test_run_reports_cache_write_failure_and_closes_cache(
    request_services: _NetworkTransport, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A failed cache publication is surfaced and the cache is still closed."""
    closed: list[bool] = []
    original_close = factory.DiskCacheBackend.close

    async def close(cache: factory.DiskCacheBackend) -> None:
        await original_close(cache)
        closed.append(True)

    async def fail_write(*args: object, **kwargs: object) -> bool:
        raise CacheBackendError("cache write failed")

    async def send(request: HttpRequest) -> HttpResponse:
        request_services.requests.append(request)
        return HttpResponse(
            status=200,
            data={"source": "network"},
            headers={"cache-control": "max-age=60"},
        )

    monkeypatch.setattr(factory.DiskCacheBackend, "close", close)
    monkeypatch.setattr(factory.DiskCacheBackend, "set_if_version", fail_write)
    monkeypatch.setattr(request_services, "send", send)
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 1
    assert json.loads(result.stdout)["result"]["error"]["code"] == "cache_error"
    assert closed == [True]
    assert request_services.closed


@pytest.mark.parametrize("command", [app, validate_app], ids=["run", "validate"])
def test_cli_redacts_rejected_authorization_header(
    command: typer.Typer, request_services: _NetworkTransport
) -> None:
    """CLI result envelopes must not echo caller-provided authorization secrets."""
    result = runner.invoke(
        command,
        ["--quiet", "--input-format", "json"],
        input=(
            '{"operation_id":"GetStatus","header_parameters":'
            '{"Authorization":"Bearer secret-token"}}'
        ),
    )

    assert result.exit_code == 1
    assert "secret-token" not in result.stdout
    assert "secret-token" not in result.stderr
    assert not request_services.requests


def test_run_persists_rate_limit_cooldown_between_invocations(
    request_services: _NetworkTransport, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A later CLI invocation does not send while a recorded cooldown is active."""

    async def limited(request: HttpRequest) -> HttpResponse:
        request_services.requests.append(request)
        return HttpResponse(
            status=429,
            data={"error": "limited"},
            retry_after=(datetime.now(UTC) + timedelta(seconds=30)).isoformat(),
        )

    monkeypatch.setattr(request_services, "send", limited)
    options = ["--quiet", "--input-format", "json"]
    first = runner.invoke(app, options, input='{"operation_id":"GetStatus"}')
    second = runner.invoke(app, options, input='{"operation_id":"GetStatus"}')

    assert first.exit_code == 1
    assert second.exit_code == 1
    assert len(request_services.requests) == 1
    assert json.loads(second.stdout)["result"]["error"]["code"] == "rate_limit_error"


def test_run_uses_auth_manager_settings_without_exposing_token(
    tmp_path: Path,
    cli_settings: EveLinkSettings,
    request_services: _NetworkTransport,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Authorized CLI requests use the nested database and keep tokens private."""
    auth_settings = EveAuthManagerSettings(
        application_directory=tmp_path / "auth",
        authorization_database_path=tmp_path / "auth" / "credentials.sqlite",
        logging_directory=tmp_path / "auth" / "logs",
    )
    cli_settings = replace(cli_settings, eve_auth_settings=auth_settings)
    paths: list[Path] = []

    class Auth:
        def __init__(self, *, settings: EveAuthManagerSettings) -> None:
            paths.append(settings.authorization_database_path)

        async def lookup_token(
            self, *, credential_name: str, character_id: int
        ) -> str | None:
            assert (credential_name, character_id) == ("app", 42)
            return "secret-token"

        async def lookup_credential_id(self, *, credential_name: str) -> str | None:
            return f"credential:{credential_name}"

        async def lookup_authorization(
            self, *, credential_name: str, character_id: int
        ) -> tuple[str, str] | None:
            return f"credential:{credential_name}", "secret-token"

        async def authorization_valid(
            self, *, credential_id: str, character_id: int
        ) -> bool:
            return True

    monkeypatch.setattr(factory, "EveAuthManagerAdapter", Auth)
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json"],
        input=(
            '{"operation_id":"GetStatus","authorization":'
            '{"credential_name":"app","character_id":42}}'
        ),
        obj={SETTINGS_KEY: cli_settings},
    )

    assert result.exit_code == 0, result.stderr
    assert paths == [auth_settings.authorization_database_path]
    assert (
        request_services.requests[0].headers["Authorization"] == "Bearer secret-token"
    )
    assert "secret-token" not in result.stdout
    assert "secret-token" not in result.stderr


def test_run_reports_missing_auth_storage_as_structured_failure(
    request_services: _NetworkTransport,
) -> None:
    """Missing authorization storage is reported without sending a request."""
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json"],
        input=(
            '{"operation_id":"GetStatus","authorization":'
            '{"credential_name":"app","character_id":42}}'
        ),
    )

    assert result.exit_code != 0
    record = json.loads(result.stdout)
    assert record["result"]["status"] == "error"
    assert record["result"]["error"]["code"] == "auth_error"
    assert not request_services.requests


def test_run_collects_declared_x_pages(
    paged_schema: Path,
    request_services: _NetworkTransport,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Paginated requests return the complete collection, not page one."""

    async def pages(request: HttpRequest) -> HttpResponse:
        request_services.requests.append(request)
        return HttpResponse(
            status=200,
            data=[request.query["page"]],
            headers={
                "x-pages": "2",
                "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
            },
        )

    monkeypatch.setattr(request_services, "send", pages)
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json", "--schema", str(paged_schema)],
        input='{"operation_id":"GetOrders"}',
    )

    assert result.exit_code == 0, result.stderr
    assert json.loads(result.stdout)["result"]["data"] == [1, 2]
    assert [request.query["page"] for request in request_services.requests] == [1, 2, 1]


@pytest.mark.parametrize("status", [420, 429])
@pytest.mark.parametrize("failure_page", [1, 2])
def test_paginated_rate_limit_persists_cooldown(
    paged_schema: Path,
    request_services: _NetworkTransport,
    monkeypatch: pytest.MonkeyPatch,
    status: int,
    failure_page: int,
) -> None:
    """A rate-limited page prevents further sends in another invocation."""

    async def limited(request: HttpRequest) -> HttpResponse:
        request_services.requests.append(request)
        if request.query["page"] != failure_page:
            return HttpResponse(
                status=200,
                data=[1],
                headers={
                    "x-pages": "2",
                    "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
                },
            )
        deadline = datetime.now(UTC) + timedelta(seconds=30)
        return HttpResponse(
            status=status,
            data={"error": "limited"},
            retry_after=deadline if status == 429 else None,
            error_limit_reset=deadline if status == 420 else None,
        )

    monkeypatch.setattr(request_services, "send", limited)
    options = ["--quiet", "--input-format", "json", "--schema", str(paged_schema)]
    first = runner.invoke(app, options, input='{"operation_id":"GetOrders"}')
    second = runner.invoke(app, options, input='{"operation_id":"GetOrders"}')

    assert first.exit_code == 1
    assert second.exit_code == 1
    assert len(request_services.requests) == failure_page
    assert json.loads(first.stdout)["result"]["error"]["http_status"] == status
    assert json.loads(second.stdout)["result"]["error"]["code"] == "rate_limit_error"


@pytest.mark.parametrize("retry", [False, True])
def test_paginated_requests_reserve_each_page_attempt(
    paged_schema: Path,
    request_services: _NetworkTransport,
    monkeypatch: pytest.MonkeyPatch,
    retry: bool,
) -> None:
    """Every page, retry, and consistency recheck has its own reservation."""
    reservations: list[str] = []
    original = factory.PersistentRateLimitState.reserve

    async def reserve(
        state: factory.PersistentRateLimitState, *, bucket: str, cost: int
    ) -> object:
        reservation = await original(state, bucket=bucket, cost=cost)
        reservations.append(reservation.reservation_id)
        return reservation

    async def send(request: HttpRequest) -> HttpResponse:
        request_services.requests.append(request)
        if retry and len(request_services.requests) == 2:
            return HttpResponse(status=503, data=None)
        return HttpResponse(
            status=200,
            data=[request.query["page"]],
            headers={
                "x-pages": "2",
                "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
            },
        )

    monkeypatch.setattr(factory.PersistentRateLimitState, "reserve", reserve)
    monkeypatch.setattr(request_services, "send", send)

    def no_delay(start: float, end: float) -> float:
        return 0.0

    monkeypatch.setattr("pfmsoft.eve_link.retry.random.uniform", no_delay)
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json", "--schema", str(paged_schema)],
        input='{"operation_id":"GetOrders"}',
    )

    assert result.exit_code == 0, result.stderr
    expected_pages = [1, 2, 2, 1] if retry else [1, 2, 1]
    assert [request.query["page"] for request in request_services.requests] == (
        expected_pages
    )
    assert len(set(reservations)) == len(expected_pages)


def test_paginated_request_honors_cooldown_between_pages(
    paged_schema: Path,
    request_services: _NetworkTransport,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A newly published global cooldown prevents the next page from sending."""
    states: list[factory.PersistentRateLimitState] = []
    original = factory.PersistentRateLimitState.reserve

    async def reserve(
        state: factory.PersistentRateLimitState, *, bucket: str, cost: int
    ) -> object:
        reservation = await original(state, bucket=bucket, cost=cost)
        states.append(state)
        return reservation

    async def send(request: HttpRequest) -> HttpResponse:
        request_services.requests.append(request)
        await states[-1].set_cooldown(
            bucket=GLOBAL_ERROR_LIMIT_BUCKET,
            deadline=datetime.now(UTC) + timedelta(seconds=30),
        )
        return HttpResponse(
            status=200,
            data=[1],
            headers={
                "x-pages": "2",
                "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
            },
        )

    monkeypatch.setattr(factory.PersistentRateLimitState, "reserve", reserve)
    monkeypatch.setattr(request_services, "send", send)
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json", "--schema", str(paged_schema)],
        input='{"operation_id":"GetOrders"}',
    )

    assert result.exit_code == 1
    assert len(request_services.requests) == 1
    assert json.loads(result.stdout)["result"]["error"]["code"] == "rate_limit_error"


def test_run_closes_transport_when_schema_is_invalid(
    tmp_path: Path, request_services: _NetworkTransport
) -> None:
    """Failed schema initialization releases the network client."""
    schema = tmp_path / "invalid.json"
    schema.write_text("{}", encoding="utf-8")
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json", "--schema", str(schema)],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code != 0
    assert "Unable to execute request" in result.stderr
    assert request_services.closed


def test_run_adapter_writes_rewrite_success_to_stdout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The public run command emits one rewrite result to stdout."""
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json", "--to", "-"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0
    assert json.loads(result.stdout)["result"]["status"] == "success"


def test_run_adapter_reports_invalid_request_nonzero(tmp_path: Path) -> None:
    """Invalid rewrite requests remain serialized and produce a nonzero exit."""
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json", "--to", "-"],
        input='{"operation_id":"Unknown"}',
    )

    assert result.exit_code != 0
    assert json.loads(result.stdout)["result"]["status"] == "invalid"


def test_run_adapter_can_write_plain_json_file(tmp_path: Path) -> None:
    """Plain JSON output is written atomically to the requested destination."""
    output = tmp_path / "result.json"
    result = runner.invoke(
        app,
        [
            "--from",
            "-",
            "--input-format",
            "json",
            "--to",
            str(output),
            "--plain",
            "--quiet",
            "--overwrite",
        ],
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
    assert sorted(record["input_index"] for record in records) == [0, 1]
    assert {
        record["input_index"]: record["result"]["status"] for record in records
    } == {
        0: "success",
        1: "invalid",
    }


def test_run_adapter_accepts_jsonl_and_writes_jsonl(tmp_path: Path) -> None:
    """JSONL input and output preserve one complete result record per line."""
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "jsonl", "--output-format", "jsonl"],
        input='{"operation_id":"GetStatus"}\n{"operation_id":"Unknown"}\n',
    )

    assert result.exit_code != 0
    records = [json.loads(line) for line in result.stdout.splitlines()]
    assert sorted(record["input_index"] for record in records) == [0, 1]


def test_run_streams_completed_results_with_bounded_lookahead(
    tmp_path: Path,
    request_services: _NetworkTransport,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Completed JSONL results are privately staged during concurrent execution."""
    destination = tmp_path / "output.jsonl"

    async def send(request: HttpRequest) -> HttpResponse:
        request_services.requests.append(request)
        return HttpResponse(status=200, data={"ok": True})

    monkeypatch.setattr(request_services, "send", send)
    result = runner.invoke(
        app,
        [
            "--quiet",
            "--input-format",
            "jsonl",
            "--to",
            str(destination),
        ],
        input='{"operation_id":"GetStatus"}\n{"operation_id":"GetStatus"}\n',
    )

    assert result.exit_code == 0, result.stderr
    assert len(request_services.requests) == 2
    records = [json.loads(line) for line in destination.read_text().splitlines()]
    assert sorted(record["input_index"] for record in records) == [0, 1]


def test_run_reads_jsonl_with_bounded_lookahead(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Streaming JSONL input is processed with bounded concurrency."""

    async def records(_: Path) -> AsyncIterator[DecodedRequest | InvalidRequestRecord]:
        yield decode_request_record('{"operation_id":"GetStatus"}')
        yield decode_request_record('{"operation_id":"GetStatus"}')

    monkeypatch.setattr(run_command, "stream_jsonl_requests", records, raising=False)
    result = runner.invoke(app, ["--quiet", "--input-format", "jsonl"], input="unused")

    assert result.exit_code == 0, result.stderr
    assert len(json.loads(result.stdout)) == 2


def test_run_reads_json_document_with_bounded_lookahead(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """JSON array input is processed with bounded concurrency."""

    async def events(_: Path) -> AsyncIterator[JsonDocumentEvent]:
        yield JsonDocumentStart(is_batch=True)
        yield decode_request_record('{"operation_id":"GetStatus"}')
        yield decode_request_record('{"operation_id":"GetStatus"}')

    monkeypatch.setattr(run_command, "stream_json_document", events, raising=False)
    result = runner.invoke(app, ["--quiet", "--input-format", "json"], input="unused")

    assert result.exit_code == 0, result.stderr
    assert len(json.loads(result.stdout)) == 2


def test_run_publishes_completed_results_after_malformed_json(
    tmp_path: Path, request_services: _NetworkTransport
) -> None:
    """Late malformed JSON retains completed output but fails the invocation."""
    destination = tmp_path / "results.json"
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json", "--to", str(destination)],
        input='[{"operation_id":"GetStatus"},]',
    )

    assert result.exit_code == 1
    assert "input" in result.stderr.lower()
    assert len(request_services.requests) == 1
    records_out = json.loads(destination.read_text(encoding="utf-8"))
    assert len(records_out) == 1
    assert records_out[0]["result"]["status"] == "success"


def test_streamed_json_reports_authentication_failure_per_record(
    tmp_path: Path, request_services: _NetworkTransport
) -> None:
    """A later authorization failure is preserved as a structured result."""
    destination = tmp_path / "results.json"
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json", "--to", str(destination)],
        input=(
            '[{"operation_id":"GetStatus"},'
            '{"operation_id":"GetStatus","authorization":'
            '{"credential_name":"app","character_id":42}}]'
        ),
    )

    assert result.exit_code == 1
    records = json.loads(destination.read_text(encoding="utf-8"))
    assert len(records) == 2
    auth_record = next(record for record in records if record["input_index"] == 1)
    assert auth_record["result"]["error"]["code"] == "auth_error"
    assert len(request_services.requests) == 1


def test_streamed_authorization_is_initialized_when_needed(
    tmp_path: Path,
    cli_settings: EveLinkSettings,
    request_services: _NetworkTransport,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A later authorized input uses the nested authentication configuration."""
    auth_settings = EveAuthManagerSettings(
        application_directory=tmp_path / "auth",
        authorization_database_path=tmp_path / "auth" / "credentials.sqlite",
        logging_directory=tmp_path / "auth" / "logs",
    )
    cli_settings = replace(cli_settings, eve_auth_settings=auth_settings)
    initialized: list[int] = []

    class Auth:
        def __init__(self, *, settings: EveAuthManagerSettings) -> None:
            initialized.append(len(request_services.requests))
            assert settings.authorization_database_path == (
                auth_settings.authorization_database_path
            )

        async def lookup_token(
            self, *, credential_name: str, character_id: int
        ) -> str | None:
            return "secret-token"

        async def lookup_credential_id(self, *, credential_name: str) -> str | None:
            return f"credential:{credential_name}"

        async def lookup_authorization(
            self, *, credential_name: str, character_id: int
        ) -> tuple[str, str] | None:
            return f"credential:{credential_name}", "secret-token"

        async def authorization_valid(
            self, *, credential_id: str, character_id: int
        ) -> bool:
            return True

    monkeypatch.setattr(factory, "EveAuthManagerAdapter", Auth)
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "jsonl"],
        input=(
            '{"operation_id":"GetStatus"}\n'
            '{"operation_id":"GetStatus","authorization":'
            '{"credential_name":"app","character_id":42}}\n'
        ),
        obj={SETTINGS_KEY: cli_settings},
    )

    assert result.exit_code == 0, result.stderr
    assert initialized == [0]
    assert sorted(
        "Authorization" in request.headers for request in request_services.requests
    ) == [False, True]
    assert "secret-token" not in result.stdout + result.stderr


def test_streamed_auth_failure_preserves_completed_file(
    tmp_path: Path, request_services: _NetworkTransport
) -> None:
    """Missing authentication storage is preserved as a structured result."""
    destination = tmp_path / "results.json"
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "jsonl", "--to", str(destination)],
        input=(
            '{"operation_id":"GetStatus"}\n'
            '{"operation_id":"GetStatus","authorization":'
            '{"credential_name":"app","character_id":42}}\n'
        ),
    )

    assert result.exit_code == 1
    records = json.loads(destination.read_text(encoding="utf-8"))
    assert len(records) == 2
    auth_record = next(record for record in records if record["input_index"] == 1)
    assert auth_record["result"]["error"]["code"] == "auth_error"
    assert len(request_services.requests) == 1


@pytest.mark.parametrize("command", [app, validate_app], ids=["run", "validate"])
def test_cli_continues_after_invalid_jsonl_records(command: typer.Typer) -> None:
    """Malformed and blank lines are indexed without exposing submitted secrets."""
    result = runner.invoke(
        command,
        ["--quiet", "--input-format", "jsonl", "--output-format", "json"],
        input=(
            '{"operation_id":"GetStatus","operation_id":"secret"}\n'
            '\n{"operation_id":"GetStatus"}\n'
        ),
    )

    assert result.exit_code == 1
    records = json.loads(result.stdout)
    assert [record["input_index"] for record in records] == [0, 1, 2]
    assert [record["request"] for record in records[:2]] == [None, None]
    assert records[2]["request"] == {"operation_id": "GetStatus"}
    assert "secret" not in result.stdout + result.stderr


@pytest.mark.parametrize("command", [app, validate_app], ids=["run", "validate"])
def test_cli_continues_after_invalid_utf8_jsonl(command: typer.Typer) -> None:
    """Malformed bytes affect only their JSONL record."""
    result = runner.invoke(
        command,
        ["--quiet", "--input-format", "jsonl"],
        input=b'\xff\n{"operation_id":"GetStatus"}\n',
    )

    assert result.exit_code == 1
    records = json.loads(result.stdout)
    assert sorted(record["input_index"] for record in records) == [0, 1]
    assert records[0]["request"] is None
    assert records[1]["request"] == {"operation_id": "GetStatus"}


@pytest.mark.parametrize("command", [app, validate_app], ids=["run", "validate"])
def test_cli_rejects_duplicate_keys_in_json_array(command: typer.Typer) -> None:
    """Duplicate keys in one array item do not discard subsequent items."""
    result = runner.invoke(
        command,
        ["--quiet", "--input-format", "json"],
        input=(
            '[{"operation_id":"GetStatus","request_body":{"a":1,"a":2}},'
            '{"operation_id":"GetStatus"}]'
        ),
    )

    assert result.exit_code == 1
    records = json.loads(result.stdout)
    assert [record["input_index"] for record in records] == [0, 1]
    assert records[0]["request"] is None
    assert records[1]["request"] == {"operation_id": "GetStatus"}


@pytest.mark.parametrize("command", [app, validate_app], ids=["run", "validate"])
@pytest.mark.parametrize(
    ("input_format", "content", "is_batch"),
    [
        ("json", '{"operation_id":"GetStatus"}', False),
        ("json", '[{"operation_id":"GetStatus"}]', True),
        ("jsonl", '{"operation_id":"GetStatus"}\n', True),
    ],
)
def test_cli_json_shape_follows_input_shape(
    command: typer.Typer, input_format: str, content: str, is_batch: bool
) -> None:
    """A single-element batch remains a JSON array in either batch input format."""
    result = runner.invoke(
        command,
        ["--quiet", "--input-format", input_format, "--output-format", "json"],
        input=content,
    )

    assert result.exit_code == 0, result.stderr
    assert isinstance(json.loads(result.stdout), list) is is_batch


@pytest.mark.parametrize("command", [app, validate_app], ids=["run", "validate"])
def test_cli_requires_output_format_for_unknown_file_extension(
    tmp_path: Path, command: typer.Typer, request_services: _NetworkTransport
) -> None:
    """Ambiguous output filenames require an explicit format before execution."""
    destination = tmp_path / "output.data"
    result = runner.invoke(
        command,
        ["--quiet", "--to", str(destination)],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 1
    assert "--output-format" in result.stderr
    assert not destination.exists()
    assert not request_services.requests


@pytest.mark.parametrize("command", [app, validate_app], ids=["run", "validate"])
def test_cli_explicit_output_format_overrides_filename(
    tmp_path: Path, command: typer.Typer
) -> None:
    """An explicit output format is independent of the destination suffix."""
    destination = tmp_path / "output.data"
    result = runner.invoke(
        command,
        [
            "--quiet",
            "--input-format",
            "json",
            "--to",
            str(destination),
            "--output-format",
            "jsonl",
        ],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0, result.stderr
    assert json.loads(destination.read_text(encoding="utf-8"))["input_index"] == 0


@pytest.mark.parametrize("command", [app, validate_app], ids=["run", "validate"])
def test_cli_reports_malformed_json_document_before_execution(
    command: typer.Typer, request_services: _NetworkTransport
) -> None:
    """Invalid document framing is an invocation error, not a result record."""
    result = runner.invoke(
        command,
        ["--quiet", "--input-format", "json"],
        input="[,",
    )

    assert result.exit_code == 1
    assert not result.stdout
    assert "input" in result.stderr.lower()
    assert not request_services.requests


@pytest.mark.parametrize("command", [app, validate_app], ids=["run", "validate"])
def test_cli_source_failure_before_results_leaves_stdout_empty(
    tmp_path: Path, command: typer.Typer
) -> None:
    """A missing streaming input must not emit a partial JSON array."""
    result = runner.invoke(
        command, ["--quiet", "--from", str(tmp_path / "missing.jsonl")]
    )

    assert result.exit_code == 1
    assert result.stdout == ""
    assert "missing.jsonl" in result.stderr


@pytest.mark.parametrize("command", [app, validate_app], ids=["run", "validate"])
@pytest.mark.parametrize(("input_format", "content"), [("json", "[]"), ("jsonl", "")])
def test_empty_batch_produces_empty_json_array(
    command: typer.Typer, input_format: str, content: str
) -> None:
    """Deferring the opening bracket still produces valid empty batch output."""
    result = runner.invoke(
        command, ["--quiet", "--input-format", input_format], input=content
    )

    assert result.exit_code == 0, result.stderr
    assert json.loads(result.stdout) == []


@pytest.mark.parametrize("command", [app, validate_app], ids=["run", "validate"])
@pytest.mark.parametrize("source_type", ["stdin", "unrecognized"])
def test_cli_requires_explicit_format_for_ambiguous_input(
    tmp_path: Path,
    command: typer.Typer,
    request_services: _NetworkTransport,
    source_type: str,
) -> None:
    """Stdin and unrecognized filenames must not be guessed from contents."""
    arguments = ["--quiet"]
    if source_type == "unrecognized":
        source = tmp_path / "requests.data"
        source.write_text('{"operation_id":"GetStatus"}', encoding="utf-8")
        arguments.extend(["--from", str(source)])
    result = runner.invoke(
        command,
        arguments,
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 1
    assert "--input-format" in result.stderr
    assert not result.stdout
    assert not request_services.requests


@pytest.mark.parametrize("command", [app, validate_app], ids=["run", "validate"])
def test_cli_input_format_overrides_filename(
    tmp_path: Path, command: typer.Typer
) -> None:
    """An explicit input format takes precedence over a recognized suffix."""
    source = tmp_path / "requests.json"
    source.write_text('{"operation_id":"GetStatus"}\n', encoding="utf-8")
    result = runner.invoke(
        command, ["--quiet", "--from", str(source), "--input-format", "jsonl"]
    )

    assert result.exit_code == 0, result.stderr
    assert len(json.loads(result.stdout)) == 1


def test_run_adapter_details_adds_metadata_to_stdout(tmp_path: Path) -> None:
    """Details mode adds safe response metadata while progress stays off stdout."""
    result = runner.invoke(
        app,
        ["--details", "--quiet", "--input-format", "json", "--output-format", "json"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0
    record = json.loads(result.stdout)
    assert record["input_index"] == 0
    assert record["result"]["status"] == "success"
    assert "data" in record["result"]
    assert "details" in record["result"]
    assert result.stderr == ""


def test_run_adapter_omits_details_by_default() -> None:
    """Default output retains the compact successful response shape."""
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json", "--output-format", "json"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0
    assert "details" not in json.loads(result.stdout)["result"]


@pytest.mark.parametrize("command", [app, validate_app], ids=["run", "validate"])
def test_cli_reports_result_warnings_even_when_quiet(
    command: typer.Typer, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Warnings remain in result envelopes and are also reported on stderr."""
    method = "_execute_one" if command is app else "_validate_one"
    original = cast(_Processor, vars(EveLink)[method])

    async def with_warning(
        eve_link: EveLink,
        submitted: RequestInput,
        input_index: int,
        *,
        job: EveLinkJob,
    ) -> EsiResult:
        result = await original(eve_link, submitted, input_index, job=job)
        result.warnings = [EsiWarning(code="example", message="warning detail")]
        return result

    monkeypatch.setattr(EveLink, method, with_warning)
    result = runner.invoke(
        command,
        ["--quiet", "--input-format", "json"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0, result.stderr
    assert "warning detail" in result.stderr
    assert json.loads(result.stdout)["warnings"][0]["code"] == "example"


@pytest.mark.parametrize(
    ("command", "message"),
    [
        pytest.param(app, "1 request failed.", id="run"),
        pytest.param(validate_app, "1 request validation failed.", id="validate"),
    ],
)
def test_cli_reports_failed_results_even_when_quiet(
    command: typer.Typer, message: str
) -> None:
    """Quiet mode does not suppress diagnostics for unsuccessful results."""
    result = runner.invoke(
        command,
        ["--quiet", "--input-format", "json"],
        input='{"operation_id":"Unknown"}',
    )

    assert result.exit_code == 1
    assert json.loads(result.stdout)["result"]["status"] == "invalid"
    assert message in result.stderr


def test_run_reports_exact_failed_request_count() -> None:
    """Bulk execution reports the number of unsuccessful request results."""
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json"],
        input='[{"operation_id":"Unknown"},{"operation_id":"Unknown"}]',
    )

    assert result.exit_code == 1
    assert "2 requests failed." in result.stderr


@pytest.fixture
def terminal_stderr(monkeypatch: pytest.MonkeyPatch) -> None:
    """Render progress as if stderr were attached to a terminal."""
    monkeypatch.setattr(run_command, "Console", partial(Console, force_terminal=True))


def test_run_adapter_progress_is_not_structured_stdout(
    terminal_stderr: None,
) -> None:
    """Terminal progress text never becomes part of JSON stdout."""
    result = runner.invoke(
        app,
        ["--input-format", "json", "--output-format", "json"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0
    assert json.loads(result.stdout)["result"]["status"] == "success"
    assert "1/1" in result.stderr
    assert "Elapsed" in result.stderr
    assert "network req/s" in result.stderr
    assert "cache hits" in result.stderr
    assert "ETA" in result.stderr


def test_run_displays_page_progress_before_paginated_result(
    paged_schema: Path,
    request_services: _NetworkTransport,
    monkeypatch: pytest.MonkeyPatch,
    terminal_stderr: None,
) -> None:
    """The page bar advances while the logical result is still pending."""
    page_visible = asyncio.Event()
    updates: list[tuple[float | None, float | None]] = []
    network_counts: list[int] = []
    original_update = run_command.Progress.update
    original_metrics = run_command._progress_metrics

    def observe_metrics(snapshot: ProgressSnapshot) -> tuple[float, int, str]:
        network_counts.append(snapshot.network_requests_completed)
        return original_metrics(snapshot)

    def observe_update(
        progress: Progress,
        task_id: TaskID,
        *,
        completed: float | None = None,
        total: float | None = None,
        metrics: str = "",
        **_fields: object,
    ) -> None:
        if progress.tasks[task_id].description == "Pages":
            updates.append((completed, total))
            if completed == 1 and total == 2:
                page_visible.set()
        original_update(
            progress, task_id, completed=completed, total=total, metrics=metrics
        )

    async def send(request: HttpRequest) -> HttpResponse:
        page = request.query["page"]
        if page == 2:
            await asyncio.wait_for(page_visible.wait(), timeout=2)
        return HttpResponse(
            status=200,
            data=[page],
            headers={
                "x-pages": "2",
                "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
            },
        )

    monkeypatch.setattr(run_command.Progress, "update", observe_update)
    monkeypatch.setattr(run_command, "_progress_metrics", observe_metrics)
    monkeypatch.setattr(request_services, "send", send)
    result = runner.invoke(
        app,
        ["--input-format", "json", "--schema", str(paged_schema)],
        input='{"operation_id":"GetOrders"}',
    )

    assert result.exit_code == 0, result.stderr
    assert (1, 2) in updates
    assert (2, 2) in updates
    assert json.loads(result.stdout)["result"]["status"] == "success"
    assert "Pages" in result.stderr
    assert network_counts[-1] == 3
    quiet = runner.invoke(
        app,
        ["--quiet", "--input-format", "json", "--schema", str(paged_schema)],
        input='{"operation_id":"GetOrders"}',
    )
    assert quiet.exit_code == 0, quiet.stderr
    assert "Pages" not in quiet.stderr


@pytest.mark.parametrize(
    (
        "completed",
        "cache_hits",
        "failed",
        "network_completed",
        "elapsed",
        "total",
        "expected_rate",
        "expected_eta",
    ),
    [
        (5, 2, 0, 3, 3.0, 10, 1.0, "3s"),
        (2, 0, 2, 0, 1.0, 2, 0.0, "0s"),
        (1, 0, 0, 10, 2.0, 4, 5.0, "6s"),
        (0, 0, 0, 0, 0.0, None, 0.0, "--"),
    ],
)
def test_progress_metrics_use_network_attempts_and_logical_eta(
    completed: int,
    cache_hits: int,
    failed: int,
    network_completed: int,
    elapsed: float,
    total: int | None,
    expected_rate: float,
    expected_eta: str,
) -> None:
    """Network rate counts attempts; ETA uses logical completions, not page sends."""
    rate, returned_cache_hits, eta = run_command._progress_metrics(
        ProgressSnapshot(
            total=total,
            completed=completed,
            failed=failed,
            cache_hits=cache_hits,
            network_requests_completed=network_completed,
            elapsed_seconds=elapsed,
        )
    )

    assert rate == expected_rate
    assert returned_cache_hits == cache_hits
    assert eta == expected_eta


def test_run_progress_updates_before_the_batch_finishes(
    request_services: _NetworkTransport,
    monkeypatch: pytest.MonkeyPatch,
    terminal_stderr: None,
) -> None:
    """Streaming progress reflects each completed result, not only the final count."""
    updates: list[int] = []
    seen_during_second: list[int] = []
    original_update = run_command.Progress.update

    def observe_update(
        progress: Progress,
        task_id: TaskID,
        *,
        completed: float | None = None,
        total: float | None = None,
        **_fields: float | str,
    ) -> None:
        if isinstance(completed, int):
            updates.append(completed)
        original_update(progress, task_id, completed=completed, total=total)

    async def send(request: HttpRequest) -> HttpResponse:
        request_services.requests.append(request)
        if len(request_services.requests) == 2:
            await asyncio.sleep(0)
            seen_during_second.extend(updates)
        return HttpResponse(status=200, data={"ok": True})

    monkeypatch.setattr(run_command.Progress, "update", observe_update)
    monkeypatch.setattr(request_services, "send", send)
    result = runner.invoke(
        app,
        ["--input-format", "jsonl"],
        input='{"operation_id":"GetStatus"}\n{"operation_id":"GetStatus"}\n',
    )

    assert result.exit_code == 0, result.stderr
    assert 1 in seen_during_second
    assert updates[-1] == 2


def test_run_file_jsonl_progress_uses_known_total(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    terminal_stderr: None,
) -> None:
    """A regular JSONL file reports its total before the stream is complete."""
    source = tmp_path / "requests.jsonl"
    source.write_text(
        '{"operation_id":"GetStatus"}\n{"operation_id":"GetStatus"}\n',
        encoding="utf-8",
    )
    updates: list[tuple[float | None, float | None]] = []
    original_update = run_command.Progress.update

    def observe_update(
        progress: Progress,
        task_id: TaskID,
        *,
        completed: float | None = None,
        total: float | None = None,
        **_fields: float | str,
    ) -> None:
        updates.append((completed, total))
        original_update(progress, task_id, completed=completed, total=total)

    monkeypatch.setattr(run_command.Progress, "update", observe_update)

    result = runner.invoke(app, ["--from", str(source)])

    assert result.exit_code == 0, result.stderr
    assert (1, 2) in updates


def test_run_file_json_progress_uses_known_total(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    terminal_stderr: None,
) -> None:
    """A regular JSON array reports its total before streaming is complete."""
    source = tmp_path / "requests.json"
    source.write_text(
        '[{"operation_id":"GetStatus"},{"operation_id":"GetStatus"}]',
        encoding="utf-8",
    )
    updates: list[tuple[float | None, float | None]] = []
    original_update = run_command.Progress.update

    def observe_update(
        progress: Progress,
        task_id: TaskID,
        *,
        completed: float | None = None,
        total: float | None = None,
        **_fields: float | str,
    ) -> None:
        updates.append((completed, total))
        original_update(progress, task_id, completed=completed, total=total)

    monkeypatch.setattr(run_command.Progress, "update", observe_update)

    result = runner.invoke(app, ["--from", str(source)])

    assert result.exit_code == 0, result.stderr
    assert (1, 2) in updates


def test_run_omits_progress_on_redirected_stderr() -> None:
    """Nonterminal stderr contains no progress display or progress summary."""
    result = runner.invoke(
        app,
        ["--input-format", "json"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0
    assert json.loads(result.stdout)["result"]["status"] == "success"
    assert "Executing" not in result.stderr


def test_run_adapter_reports_broken_pipe_without_traceback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A broken stdout pipe exits cleanly instead of exposing a traceback."""

    def broken_write(*args: object, **kwargs: object) -> None:
        raise BrokenPipeError

    monkeypatch.setattr(run_command.ResultWriter, "write", broken_write)
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json", "--output-format", "json"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 1
    assert "Traceback" not in result.stderr


def test_output_failure_cancels_job_without_publishing(
    tmp_path: Path,
    request_services: _NetworkTransport,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A failed write stops a large job and preserves an existing destination."""
    destination = tmp_path / "output.jsonl"
    destination.write_text("original", encoding="utf-8")

    def failed_write(*args: object, **kwargs: object) -> None:
        raise OSError("output unavailable")

    monkeypatch.setattr(run_command.ResultWriter, "write", failed_write)
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "jsonl", "--to", str(destination), "--overwrite"],
        input='{"operation_id":"GetStatus"}\n' * 100,
    )

    assert result.exit_code == 1
    assert "output unavailable" in result.stderr
    assert len(request_services.requests) < 100
    assert destination.read_text(encoding="utf-8") == "original"


@pytest.mark.parametrize("command", [app, validate_app], ids=["run", "validate"])
@pytest.mark.parametrize("single", [False, True], ids=["batch", "single"])
def test_cli_cancellation_finalizes_completed_and_cancelled_results(
    tmp_path: Path,
    command: typer.Typer,
    single: bool,
    request_services: _NetworkTransport,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Interrupted jobs publish completed and accepted cancelled records."""
    destination = tmp_path / "output.json"
    if single:
        destination.write_text("original", encoding="utf-8")
    started = asyncio.Event()
    written = asyncio.Event()
    original_write = run_command.ResultWriter.write
    method = "run" if command is app else "validate"
    original_start = getattr(EveLink, method)

    def observe_write(writer: run_command.ResultWriter, result: EsiResult) -> None:
        original_write(writer, result)
        written.set()

    async def send(request: HttpRequest) -> HttpResponse:
        request_services.requests.append(request)
        if len(request_services.requests) == (1 if single else 2):
            started.set()
            await asyncio.Event().wait()
        return HttpResponse(status=200, data={"ok": True})

    original_validate = cast(_Processor, vars(EveLink)["_validate_one"])

    async def validate_one(
        eve_link: EveLink,
        submitted: RequestInput,
        input_index: int,
        *,
        job: EveLinkJob,
    ) -> EsiResult:
        if input_index == (0 if single else 1):
            started.set()
            await asyncio.Event().wait()
        return await original_validate(eve_link, submitted, input_index, job=job)

    def start_job(
        eve_link: EveLink,
        input_value: RequestBatchInput,
        *,
        details: bool = False,
    ) -> EveLinkJob:
        parent = asyncio.current_task()
        assert parent is not None
        job = (
            original_start(eve_link, input_value, details=details)
            if method == "run"
            else original_start(eve_link, input_value)
        )

        async def interrupt() -> None:
            await started.wait()
            if not single:
                await written.wait()
            parent.cancel()

        asyncio.create_task(interrupt())
        return job

    monkeypatch.setattr(run_command.ResultWriter, "write", observe_write)
    monkeypatch.setattr(request_services, "send", send)
    monkeypatch.setattr(EveLink, "_validate_one", validate_one)
    monkeypatch.setattr(EveLink, method, start_job)
    result = runner.invoke(
        command,
        [
            "--quiet",
            "--input-format",
            "json" if single else "jsonl",
            "--to",
            str(destination),
            "--overwrite",
        ],
        input=(
            '{"operation_id":"GetStatus"}'
            if single
            else '{"operation_id":"GetStatus"}\n{"operation_id":"GetStatus"}\n'
        ),
    )

    assert result.exit_code == 130
    assert "cancelled" in result.stderr.lower()
    if single:
        record = json.loads(destination.read_text(encoding="utf-8"))
        assert record["result"]["error"]["code"] == "cancelled"
        return
    records = json.loads(destination.read_text(encoding="utf-8"))
    assert sorted(record["input_index"] for record in records) == [0, 1]
    assert any(record["result"]["status"] in {"success", "valid"} for record in records)
    cancelled = next(record for record in records if "error" in record["result"])
    assert cancelled["result"]["error"]["code"] == "cancelled"


@pytest.mark.skipif(sys.platform == "win32", reason="Uses POSIX SIGINT delivery")
@pytest.mark.parametrize("command", ["run", "validate"])
def test_sigint_finalizes_cli_output(tmp_path: Path, command: str) -> None:
    """A real SIGINT exits 130 after publishing the interrupted batch."""
    schema = tmp_path / "schema.json"
    schema.write_text(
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
    destination = tmp_path / "results.json"
    script = textwrap.dedent(
        """
        import asyncio
        import json
        import os
        import signal
        import sys
        from pathlib import Path

        from typer.testing import CliRunner
        from pfmsoft.eve_link.api import EveLink
        from pfmsoft.eve_link.cli.request import run, validate
        from pfmsoft.eve_link.settings import SETTINGS_KEY, get_settings
        from pfmsoft.eve_link.protocols import HttpResponse

        async def pause():
            asyncio.get_running_loop().call_later(
                0.1, os.kill, os.getpid(), signal.SIGINT
            )
            await asyncio.Event().wait()

        class Transport:
            def __init__(self, **kwargs):
                self.calls = 0

            async def send(self, request):
                self.calls += 1
                if self.calls == 2:
                    await pause()
                return HttpResponse(status=200, data={"ok": True})

            async def close(self):
                pass

        original_validate = EveLink._validate_one
        async def validate_one(self, submitted, index, *, job):
            if index == 1:
                await pause()
            return await original_validate(self, submitted, index, job=job)

        import pfmsoft.eve_link.factory as factory

        factory.HttpTransportAdapter = Transport
        validate.HttpTransportAdapter = Transport
        EveLink._validate_one = validate_one
        settings = get_settings(Path(sys.argv[2]))
        app = run.app if sys.argv[1] == "run" else validate.app
        result = CliRunner().invoke(
            app,
            ["--quiet", "--input-format", "jsonl", "--schema", sys.argv[3],
             "--to", sys.argv[4]],
            input='{"operation_id":"GetStatus"}\\n{"operation_id":"GetStatus"}\\n',
            obj={SETTINGS_KEY: settings},
        )
        print(json.dumps({"exit_code": result.exit_code, "stderr": result.stderr}))
        """
    )
    process = subprocess.run(
        [
            sys.executable,
            "-c",
            script,
            command,
            str(tmp_path),
            str(schema),
            str(destination),
        ],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert process.returncode == 0, process.stderr
    result = json.loads(process.stdout)
    assert result["exit_code"] == 130, result
    assert "cancelled" in result["stderr"].lower()
    records = json.loads(destination.read_text(encoding="utf-8"))
    assert sorted(record["input_index"] for record in records) == [0, 1]
    assert any(record["result"]["status"] in {"success", "valid"} for record in records)
    cancelled = next(record for record in records if "error" in record["result"])
    assert cancelled["result"]["error"]["code"] == "cancelled"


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
        ["--quiet", "--from", "-", "--input-format", "json", "--to", str(destination)],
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

    monkeypatch.setattr(module, "stream_json_document", unexpected_parse)
    monkeypatch.setattr(module, "stream_jsonl_requests", unexpected_parse)
    result = runner.invoke(
        command,
        ["--quiet", "--input-format", "json", "--to", str(destination)],
        input="{}",
    )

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
        ["--quiet", "--input-format", "json", "--to", str(destination), "--overwrite"],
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
