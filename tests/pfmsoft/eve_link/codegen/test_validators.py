"""Tests for generated response-validator modules."""

import importlib
from pathlib import Path

import msgspec
import pytest

from pfmsoft.eve_link.codegen.models import generate_response_models
from pfmsoft.eve_link.codegen.schema import (
    ResponseSchemaContext,
    analyze_response_schemas,
)
from pfmsoft.eve_link.codegen.validators import generate_response_validators
from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.schema.models import EsiSchema
from pfmsoft.eve_link.validation import ValidatedSuccess, ValidationFailure


def _response_context() -> ResponseSchemaContext:
    schema: dict[str, object] = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/values/": {
                "get": {
                    "operationId": "GetValue",
                    "tags": ["Values"],
                    "responses": {
                        "200": {
                            "description": "Current value.",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "choice": {
                                                "oneOf": [
                                                    {
                                                        "type": "object",
                                                        "properties": {
                                                            "alpha": {"type": "string"}
                                                        },
                                                        "required": ["alpha"],
                                                    },
                                                    {
                                                        "type": "object",
                                                        "properties": {
                                                            "beta": {"type": "integer"}
                                                        },
                                                        "required": ["beta"],
                                                    },
                                                ]
                                            }
                                        },
                                        "required": ["choice"],
                                    }
                                }
                            },
                        }
                    },
                }
            }
        },
    }
    esi_schema = EsiSchema(raw_schema=schema, dereferenced_schema=schema)
    return analyze_response_schemas(schema=esi_schema)


def _bodyless_response_context() -> ResponseSchemaContext:
    schema: dict[str, object] = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/values/": {
                "get": {
                    "operationId": "GetValue",
                    "tags": ["Values"],
                    "responses": {
                        "200": {
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {"value": {"type": "string"}},
                                        "required": ["value"],
                                    }
                                }
                            }
                        },
                        "204": {"description": "No content."},
                    },
                }
            }
        },
    }
    esi_schema = EsiSchema(raw_schema=schema, dereferenced_schema=schema)
    return analyze_response_schemas(schema=esi_schema)


def _write_generated_package(
    root: Path,
    *,
    model_files: dict[str, str],
    validator_files: dict[str, str],
) -> None:
    root.mkdir(parents=True)
    (root / "__init__.py").write_text("", encoding="utf-8")
    for path, source in (model_files | validator_files).items():
        destination = root / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(source, encoding="utf-8")


def test_generated_validator_converts_the_unique_oneof_branch(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Decode the uniquely matching branch into its generated model type."""
    context = _response_context()
    models = generate_response_models(context=context)
    validators = generate_response_validators(context=context, models=models)
    package_name = "generated_api_oneof"
    package_root = tmp_path / package_name
    _write_generated_package(
        package_root,
        model_files=dict(models.files),
        validator_files=dict(validators.files),
    )
    monkeypatch.syspath_prepend(str(tmp_path))

    package = importlib.import_module(f"{package_name}.validation")
    validate = package.get_validator("GetValue")
    success = EsiSuccess(
        data={"choice": {"beta": 5}},
        http_status=200,
        received_at=None,
        expires_at=None,
        cache_status="miss",
    )
    result = validate(success)

    assert isinstance(result, ValidatedSuccess)
    assert result.success is success
    assert result.validated_model.choice.__class__.__name__ == (
        "GetValueResponseChoiceOption2"
    )
    assert result.validated_model.choice.beta == 5
    assert b"_eve_link_oneof_tag" in msgspec.json.encode(result.validated_model)


def test_generated_validator_lookup_reports_unknown_operation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Make unknown operation IDs explicit in the dynamic lookup."""
    context = _response_context()
    models = generate_response_models(context=context)
    validators = generate_response_validators(context=context, models=models)
    package_name = "generated_api_lookup"
    _write_generated_package(
        tmp_path / package_name,
        model_files=dict(models.files),
        validator_files=dict(validators.files),
    )
    monkeypatch.syspath_prepend(str(tmp_path))
    package = importlib.import_module(f"{package_name}.validation")

    with pytest.raises(KeyError, match="No validator is registered.*Missing"):
        package.get_validator("Missing")

    valid = package.get_validator("GetValue")(
        EsiSuccess(
            data={"choice": {"alpha": "pilot"}},
            http_status=200,
            received_at=None,
            expires_at=None,
            cache_status="miss",
        )
    )
    invalid = package.get_validator("GetValue")(
        EsiSuccess(
            data={"choice": {"unknown": True}},
            http_status=200,
            received_at=None,
            expires_at=None,
            cache_status="miss",
        )
    )

    assert isinstance(valid, ValidatedSuccess)
    assert isinstance(invalid, ValidationFailure)


def test_generated_validator_handles_bodyless_and_unsupported_statuses(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Require no body for 204 and reject undeclared success statuses."""
    context = _bodyless_response_context()
    models = generate_response_models(context=context)
    validators = generate_response_validators(context=context, models=models)
    package_name = "generated_api_status"
    _write_generated_package(
        tmp_path / package_name,
        model_files=dict(models.files),
        validator_files=dict(validators.files),
    )
    monkeypatch.syspath_prepend(str(tmp_path))
    package = importlib.import_module(f"{package_name}.validation")
    validate = package.get_validator("GetValue")

    bodyless = EsiSuccess(
        data=None,
        http_status=204,
        received_at=None,
        expires_at=None,
        cache_status="not-cacheable",
    )
    with_body = EsiSuccess(
        data=None,
        http_status=204,
        received_at=None,
        expires_at=None,
        cache_status="not-cacheable",
    )
    with_body.data = {"value": "unexpected"}
    bodyless_result = validate(bodyless)
    body_result = validate(with_body)
    unsupported_result = validate(
        EsiSuccess(
            data={"value": "value"},
            http_status=202,
            received_at=None,
            expires_at=None,
            cache_status="miss",
        )
    )

    assert isinstance(bodyless_result, ValidatedSuccess)
    assert bodyless_result.validated_model is None
    assert isinstance(body_result, ValidationFailure)
    assert body_result.code == "invalid_response"
    assert isinstance(unsupported_result, ValidationFailure)
    assert unsupported_result.code == "unsupported_status"
