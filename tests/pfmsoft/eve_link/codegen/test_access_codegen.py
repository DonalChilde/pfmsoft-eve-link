"""Tests for complete generated access-code packages."""

import ast
import asyncio
import importlib
import importlib.util
import json
import pkgutil
from collections.abc import AsyncIterator, Mapping
from copy import deepcopy
from importlib.resources import files
from inspect import cleandoc, signature
from pathlib import Path
from typing import Self, get_args

import msgspec
import pytest

from pfmsoft.eve_link import (
    EsiFailure,
    EsiInvalid,
    EsiResult,
    EsiSuccess,
    EveLink,
    ValidatedSuccess,
    ValidationFailure,
)
from pfmsoft.eve_link.codegen._docstrings import render_docstring
from pfmsoft.eve_link.codegen.generator import (
    GenerationError,
    generate_package,
)
from pfmsoft.eve_link.codegen.input import resolve_generation_input
from pfmsoft.eve_link.codegen.publication import publish_package
from pfmsoft.eve_link.models import EsiError, EsiWarning
from pfmsoft.eve_link.protocols import HttpRequest, HttpResponse
from pfmsoft.eve_link.request_decoding import decode_request_record
from pfmsoft.eve_link.schema.models import EsiSchema
from pfmsoft.eve_link.schema.operation_index import build_operation_index
from pfmsoft.eve_link.schema_selection import SchemaSelection
from tests.pfmsoft.eve_link.settings_helpers import make_settings


def _schema(*, timestamp: str | None = "2026-11-20T01:00:00+01:00") -> EsiSchema:
    headers = [
        {
            "name": "Accept-Language",
            "in": "header",
            "schema": {"type": "string", "enum": ["en", "de"], "default": "en"},
        },
        {
            "name": "X-Tenant",
            "in": "header",
            "schema": {"type": "string", "default": "tranquility"},
        },
    ]
    root = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/status/": {
                "get": {
                    "operationId": "GetStatus",
                    "tags": ["Status"],
                    "parameters": headers,
                    "responses": {
                        "200": {
                            "description": "Status",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {"players": {"type": "integer"}},
                                        "required": ["players"],
                                    }
                                }
                            },
                        }
                    },
                }
            }
        },
    }
    return EsiSchema(raw_schema=root, dereferenced_schema=root, timestamp=timestamp)


def test_generate_complete_package_and_validate_response(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Generate an importable factory, model and matching validator."""
    generated = generate_package(schema=_schema())
    assert generated.package_name == "esi_schema_2026_11_19"
    assert generated.files == generate_package(schema=_schema()).files
    root = tmp_path / generated.package_name
    for path, source in generated.files.items():
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        compile(source, path, "exec")
        target.write_text(source, encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))

    package = importlib.import_module(generated.package_name)
    factory = importlib.import_module(
        f"{generated.package_name}.request_factory.status"
    )
    validation = importlib.import_module(f"{generated.package_name}.validation")
    request = factory.get_status()
    result = validation.get_validator(request.operation_id)(
        EsiSuccess(
            data={"players": 12},
            http_status=200,
            received_at=None,
            expires_at=None,
            cache_status="miss",
        )
    )
    assert package.COMPATIBILITY_DATE == "2026-11-19"
    assert package.SCHEMA_RECEIVED_AT == "2026-11-20T00:00:00Z"
    assert package.AVAILABLE_LANGUAGES == ("en", "de")
    assert request.compatibility_date == package.COMPATIBILITY_DATE
    assert isinstance(result, ValidatedSuccess)
    assert result.validated_model.players == 12


def test_generated_modules_and_functions_use_triple_quoted_docstrings() -> None:
    """Emit real, consistently quoted docstrings throughout generated code."""
    generated = generate_package(schema=_schema())
    _assert_generated_docstrings(generated.files)


def test_generated_factories_share_one_language_type(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Use the package-level language alias across operation modules."""
    schema = _schema()
    assert schema.raw_schema is not None
    status = schema.raw_schema["paths"]["/status/"]["get"]
    other = deepcopy(status)
    other["operationId"] = "GetOther"
    other["tags"] = ["Other"]
    schema.raw_schema["paths"]["/other/"] = {"get": other}
    generated = generate_package(schema=schema, package_name="shared_language_test")
    publish_package(package=generated, parent=tmp_path)
    monkeypatch.syspath_prepend(str(tmp_path))

    package = importlib.import_module("shared_language_test")
    status_module = importlib.import_module(
        "shared_language_test.request_factory.status"
    )
    other_module = importlib.import_module("shared_language_test.request_factory.other")
    assert get_args(package.AcceptLanguage.__value__) == ("en", "de")
    assert package.AcceptLanguage in get_args(
        signature(status_module.get_status).parameters["accept_language"].annotation
    )
    assert package.AcceptLanguage in get_args(
        signature(other_module.get_other).parameters["accept_language"].annotation
    )
    assert not hasattr(status_module, "GetStatusAcceptLanguage")
    assert not hasattr(other_module, "GetOtherAcceptLanguage")


def test_shared_language_type_rejects_conflicting_parameter_alias() -> None:
    """Do not shadow the shared language type with another parameter enum."""
    schema = _schema()
    assert schema.raw_schema is not None
    operation = schema.raw_schema["paths"]["/status/"]["get"]
    operation["operationId"] = "Accept"
    operation["parameters"].append(
        {
            "name": "Language",
            "in": "header",
            "schema": {"type": "string", "enum": ["other"]},
        }
    )
    with pytest.raises(ValueError, match="Shared language type conflicts"):
        generate_package(schema=schema)


@pytest.mark.parametrize(
    "text",
    [
        'Use """quoted""" text.',
        'Text ending with """',
        r"Keep a literal \n sequence.",
        "Keep a terminal backslash \\",
        "Control characters: \x00\nNext line.",
    ],
)
def test_generated_docstring_literals_preserve_schema_text(text: str) -> None:
    """Keep arbitrary schema text safe and readable in generated Python."""
    rendered = render_docstring(text)
    parsed = ast.parse(rendered)
    assert ast.get_docstring(parsed) == cleandoc(text)


def _assert_generated_docstrings(sources: Mapping[str, str]) -> None:
    for path, source in sources.items():
        module = ast.parse(source, filename=path)
        assert ast.get_docstring(module), path
        module_doc = ast.get_source_segment(source, module.body[0])
        assert module_doc is not None and module_doc.lstrip("r").startswith('"""'), path
        for node in ast.walk(module):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                assert ast.get_docstring(node), f"{path}:{node.name}"
                function_doc = ast.get_source_segment(source, node.body[0])
                assert function_doc is not None and function_doc.lstrip("r").startswith(
                    '"""'
                ), f"{path}:{node.name}"


def test_generate_and_import_package_from_pinned_esi_schema(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Generate an importable package from the complete ESI schema offline."""
    snapshot = files("tests.resources").joinpath("esi_schema_2026-11-19.json")
    schema = resolve_generation_input(json.loads(snapshot.read_bytes()))
    generated = generate_package(schema=schema, package_name="snapshot_generated")
    _assert_generated_docstrings(generated.files)
    publish_package(package=generated, parent=tmp_path)
    monkeypatch.syspath_prepend(str(tmp_path))

    package = importlib.import_module(generated.package_name)
    for module in pkgutil.walk_packages(package.__path__, f"{package.__name__}."):
        importlib.import_module(module.name)

    factory = importlib.import_module("snapshot_generated.request_factory.status")
    validation = importlib.import_module("snapshot_generated.validation.status")
    request = factory.get_status()
    result = validation.validate_get_status(
        EsiSuccess(
            data={
                "players": 12,
                "server_version": "1132976",
                "start_time": "2017-01-02T12:34:56Z",
                "vip": False,
            },
            http_status=200,
            received_at=None,
            expires_at=None,
            cache_status="miss",
        )
    )
    assert request.compatibility_date == schema.compatibility_date
    assert isinstance(result, ValidatedSuccess)
    assert result.validated_model.players == 12


@pytest.mark.parametrize("kind", ["raw", "schema", "dereferenced"])
def test_generate_directly_from_input(kind: str) -> None:
    """Generate from accepted input without constructing a new EsiSchema."""
    original = _schema()
    value = (
        original.raw_schema
        if kind == "raw"
        else {"schema": original.raw_schema, "timestamp": original.timestamp}
        if kind == "schema"
        else {
            "dereferenced_schema": original.dereferenced_schema,
            "timestamp": original.timestamp,
        }
    )
    schema = resolve_generation_input(value, received_at=original.timestamp)
    assert (
        generate_package(schema=schema).files == generate_package(schema=original).files
    )


def test_obsolete_request_builder_api_is_removed() -> None:
    """The unified generator replaces the former request-builder module."""
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("pfmsoft.eve_link.request_builder.generator")


def test_generate_raw_input_rejects_reference_constraint_sibling() -> None:
    """Reject constraints that a lossy dereferencer could silently remove."""
    original = _schema()
    assert original.raw_schema is not None
    raw = deepcopy(original.raw_schema)
    raw["components"] = {"schemas": {"Count": {"type": "integer"}}}
    response = raw["paths"]["/status/"]["get"]["responses"]["200"]
    response["content"]["application/json"]["schema"]["properties"]["players"] = {
        "$ref": "#/components/schemas/Count",
        "minimum": 1,
    }
    schema = resolve_generation_input({"schema": raw, "timestamp": original.timestamp})
    with pytest.raises(ValueError, match="Unsupported schema reference sibling"):
        generate_package(schema=schema)


def test_generated_factory_and_validator_use_pinned_schema_with_eve_link(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Keep the generated date and correlation through a mocked client workflow."""
    schema = _schema()
    generated = generate_package(schema=schema, package_name="integration_generated")
    root = tmp_path / generated.package_name
    for path, source in generated.files.items():
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(source, encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))
    factory = importlib.import_module(
        f"{generated.package_name}.request_factory.status"
    )
    validation = importlib.import_module(f"{generated.package_name}.validation")

    class Transport:
        def __init__(self) -> None:
            self.requests: list[HttpRequest] = []

        async def send(self, request: HttpRequest) -> HttpResponse:
            self.requests.append(request)
            return HttpResponse(status=200, data={"players": 12}, headers={})

        async def close(self) -> None:
            pass

    def load(date: str) -> dict[str, object]:
        document = deepcopy(schema.dereferenced_schema)
        document["info"]["version"] = date
        return document

    async def scenario() -> None:
        transport = Transport()
        selection = SchemaSelection(
            available_dates=("2026-11-19", "2026-12-10"),
            loader=load,
        )
        async with EveLink(
            settings=make_settings(
                application_directory=tmp_path / "app",
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_selection=selection,
        ) as client:
            request = factory.get_status(user_data="batch-1")
            async with client.run(request) as job:
                results = [item async for item in job.results()]
        assert len(results) == 1
        result = results[0]
        assert result.request is not None
        assert result.request["user_data"] == "batch-1"
        assert result.request["compatibility_date"] == "2026-11-19"
        assert transport.requests[0].headers["X-Compatibility-Date"] == "2026-11-19"
        assert isinstance(result.result, EsiSuccess)
        validated = validation.get_validator(request.operation_id)(result.result)
        assert isinstance(validated, ValidatedSuccess)
        assert validated.validated_model.players == 12

    asyncio.run(scenario())


def test_published_factory_rejects_mismatched_runtime_schema(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A generated pinned request cannot run against a different schema index."""
    schema = _schema()
    generated = generate_package(schema=schema, package_name="mismatch_generated")
    publish_package(package=generated, parent=tmp_path)
    monkeypatch.syspath_prepend(str(tmp_path))
    factory = importlib.import_module("mismatch_generated.request_factory.status")
    runtime_schema = deepcopy(schema.dereferenced_schema)
    runtime_schema["info"]["version"] = "2026-12-10"

    class Transport:
        def __init__(self) -> None:
            self.requests: list[HttpRequest] = []

        async def send(self, request: HttpRequest) -> HttpResponse:
            self.requests.append(request)
            return HttpResponse(status=200, data={"players": 12}, headers={})

        async def close(self) -> None:
            pass

    async def scenario() -> None:
        transport = Transport()
        async with EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_index=build_operation_index(runtime_schema),
        ) as client:
            request = factory.get_status(user_data="batch-1")
            async with client.run(request) as job:
                results = [item async for item in job.results()]
        assert len(results) == 1
        result = results[0]
        assert result.request is not None
        assert result.request["compatibility_date"] == "2026-11-19"
        assert result.request["user_data"] == "batch-1"
        assert isinstance(result.result, EsiFailure)
        assert result.result.error.code == "schema_error"
        assert not transport.requests

    asyncio.run(scenario())


@pytest.mark.parametrize("outcome", ["request_failure", "invalid_response", "success"])
def test_generated_factory_handles_distinct_results(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, outcome: str
) -> None:
    """Keep request errors distinct from response validation and correlation."""
    schema = _schema()
    name = f"result_{outcome}"
    publish_package(
        package=generate_package(schema=schema, package_name=name), parent=tmp_path
    )
    monkeypatch.syspath_prepend(str(tmp_path))
    factory = importlib.import_module(f"{name}.request_factory.status")
    validators = importlib.import_module(f"{name}.validation")

    class Transport:
        async def send(self, request: HttpRequest) -> HttpResponse:
            if outcome == "request_failure":
                return HttpResponse(status=403, data={"error": "denied"}, headers={})
            data = (
                {"players": "sensitive-invalid-value"}
                if outcome == "invalid_response"
                else {"players": 12}
            )
            return HttpResponse(status=200, data=data, headers={})

        async def close(self) -> None:
            pass

    async def scenario() -> None:
        request = (
            factory.get_status()
            if outcome == "success"
            else factory.get_status(user_data="batch-1")
        )
        async with (
            EveLink(
                settings=make_settings(
                    application_directory=tmp_path / "app",
                    max_in_flight=10,
                    starts_per_minute=600,
                    log_level="INFO",
                ),
                transport=Transport(),
                schema_index=build_operation_index(schema.dereferenced_schema),
            ) as client,
            client.run(request) as job,
        ):
            results = [item async for item in job.results()]
        assert len(results) == 1
        result = results[0]
        assert result.input_index == 0
        assert result.request is not None
        assert result.request["operation_id"] == request.operation_id
        assert result.request["compatibility_date"] == "2026-11-19"
        if outcome == "success":
            assert request.user_data is msgspec.UNSET
            assert "user_data" not in result.request
        else:
            assert result.request["user_data"] == "batch-1"
        if outcome == "request_failure":
            assert isinstance(result.result, EsiFailure)
            assert result.result.error.http_status == 403
            return
        assert isinstance(result.result, EsiSuccess)
        validated = validators.get_validator(request.operation_id)(result.result)
        if outcome == "invalid_response":
            assert isinstance(validated, ValidationFailure)
            assert validated.code == "invalid_response"
            assert "sensitive-invalid-value" not in validated.message
            assert validated.success is result.result
        else:
            assert isinstance(validated, ValidatedSuccess)
            assert validated.validated_model.players == 12

    asyncio.run(scenario())


def test_invalid_record_can_have_no_request_context(tmp_path: Path) -> None:
    """An unsafe submitted record has no operation ID for validator selection."""
    schema = _schema()

    class Transport:
        async def send(self, request: HttpRequest) -> HttpResponse:
            raise AssertionError("Invalid input must not reach transport")

        async def close(self) -> None:
            pass

    async def scenario() -> None:
        record = decode_request_record(
            '{"operation_id":"GetStatus","operation_id":"GetStatus"}'
        )
        async with (
            EveLink(
                settings=make_settings(application_directory=tmp_path),
                transport=Transport(),
                schema_index=build_operation_index(schema.dereferenced_schema),
            ) as client,
            client.run(record) as job,
        ):
            results = [item async for item in job.results()]
        assert len(results) == 1
        assert results[0].request is None
        assert isinstance(results[0].result, EsiInvalid)
        assert results[0].result.errors[0].code == "duplicate_key"

    asyncio.run(scenario())


def test_documented_batch_handles_success_and_failures(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Run the maintained example against generated validators and mock results."""
    publish_package(
        package=generate_package(schema=_schema(), package_name="generated_esi"),
        parent=tmp_path,
    )
    monkeypatch.syspath_prepend(str(tmp_path))
    docs = (Path(__file__).parents[4] / "docs" / "generated-access-code.md").read_text(
        encoding="utf-8"
    )
    example = docs.split("```python\n", 1)[1].split("\n```", 1)[0]
    example_path = tmp_path / "example.py"
    example_path.write_text(example, encoding="utf-8")
    spec = importlib.util.spec_from_file_location("generated_example", example_path)
    assert spec is not None and spec.loader is not None
    example_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(example_module)

    def success(data: object) -> EsiSuccess:
        return EsiSuccess(
            data=data,
            http_status=200,
            received_at=None,
            expires_at=None,
            cache_status="miss",
        )

    context: dict[str, object] = {
        "operation_id": "GetStatus",
        "compatibility_date": "2026-11-19",
        "user_data": "batch-1",
    }

    class Job:
        async def __aenter__(self) -> Self:
            return self

        async def __aexit__(self, *args: object) -> None:
            pass

        async def results(self) -> AsyncIterator[EsiResult]:
            yield EsiResult(
                input_index=0,
                request=context,
                result=success({"players": 12}),
                warnings=[EsiWarning(code="example_warning", message="warning")],
            )
            yield EsiResult(
                input_index=1,
                request=context,
                result=success({"players": "bad"}),
            )
            yield EsiResult(
                input_index=2,
                request=context,
                result=EsiFailure(error=EsiError(code="http_error", message="failed")),
            )
            yield EsiResult(
                input_index=3,
                request=None,
                result=EsiInvalid(
                    errors=[EsiError(code="duplicate_key", message="invalid")]
                ),
            )

    class Client:
        def run(self, requests: object) -> Job:
            return Job()

    asyncio.run(example_module.run_batch(Client(), []))
    output = capsys.readouterr().out
    assert "user_data batch-1" in output
    assert "warning: example_warning" in output
    assert "validated: GetStatusResponse" in output
    assert "response validation failed: invalid_response" in output
    assert "request failed: http_error" in output
    assert "request context is unavailable" in output
    assert "invalid request: ['duplicate_key']" in output

    direct_example = docs.split("```python\n", 2)[2].split("\n```", 1)[0]
    example_path.write_text(direct_example, encoding="utf-8")
    direct_spec = importlib.util.spec_from_file_location("direct_example", example_path)
    assert direct_spec is not None and direct_spec.loader is not None
    direct_module = importlib.util.module_from_spec(direct_spec)
    direct_spec.loader.exec_module(direct_module)
    direct_module.show_players(success({"players": 12}))
    direct_module.show_players(success({"players": "bad"}))
    direct_output = capsys.readouterr().out
    assert "players: 12" in direct_output
    assert "response validation failed: invalid_response" in direct_output


@pytest.mark.parametrize("name", ["../outside", "bad-name", "class", ""])
def test_generate_package_rejects_invalid_package_names(name: str) -> None:
    """Prevent invalid imports and paths outside the output parent."""
    with pytest.raises(GenerationError, match="package name"):
        generate_package(schema=_schema(), package_name=name)


def test_generate_package_requires_schema_receipt_timestamp() -> None:
    """Do not invent a receipt timestamp for a schema without one."""
    with pytest.raises(GenerationError, match="SCHEMA_RECEIVED_AT"):
        generate_package(schema=_schema(timestamp=None))


@pytest.mark.parametrize(
    ("header", "key", "message"),
    [
        (0, "enum", "AVAILABLE_LANGUAGES"),
        (0, "default", "Accept-Language"),
        (1, "default", "X-Tenant"),
    ],
)
def test_generate_package_requires_schema_release_metadata(
    header: int, key: str, message: str
) -> None:
    """Reject missing release metadata instead of substituting defaults."""
    schema = _schema()
    assert schema.raw_schema is not None
    parameters = schema.raw_schema["paths"]["/status/"]["get"]["parameters"]
    parameters[header]["schema"].pop(key)

    with pytest.raises(GenerationError, match=message):
        generate_package(schema=schema)
