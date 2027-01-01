"""Tests for complete generated access-code packages."""

import asyncio
import importlib
from copy import deepcopy
from pathlib import Path

import pytest

from pfmsoft.eve_link import EsiSuccess, EveLink, ValidatedSuccess
from pfmsoft.eve_link.codegen.generator import (
    GenerationError,
    generate_package,
)
from pfmsoft.eve_link.protocols import HttpRequest, HttpResponse
from pfmsoft.eve_link.schema.models import EsiSchema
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
