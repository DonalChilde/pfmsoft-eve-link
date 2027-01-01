"""Tests for shared generated-response validation."""

from typing import cast

import pytest

from pfmsoft.eve_link import ValidatedSuccess as PublicValidatedSuccess
from pfmsoft.eve_link import ValidationFailure as PublicValidationFailure
from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)


def test_validation_result_types_are_reexported_from_package_root() -> None:
    """Expose the shared validation result types through the public package."""
    assert PublicValidatedSuccess is ValidatedSuccess
    assert PublicValidationFailure is ValidationFailure


def _success(data: object, *, status: int = 200) -> EsiSuccess:
    return EsiSuccess(
        data=data,
        http_status=status,
        received_at=None,
        expires_at=None,
        cache_status="not-cacheable" if status == 204 else "miss",
    )


def _validate(
    success: EsiSuccess,
    schema: object,
    *,
    operation_id: str = "GetValue",
    compatibility_date: str = "2026-11-19",
):
    return _validate_generated_response(
        success=success,
        operation_id=operation_id,
        compatibility_date=compatibility_date,
        response_schemas={200: schema},
        decoders={200: lambda value: value},
    )


def test_validate_generated_response_preserves_success_and_typed_value() -> None:
    """Return the decoded value together with the original success object."""
    success = _success({"value": 3})

    result = _validate(
        success, {"type": "object", "properties": {"value": {"type": "integer"}}}
    )

    assert isinstance(result, ValidatedSuccess)
    assert result.validated_model == {"value": 3}
    assert result.success is success


def test_validate_generated_response_rejects_invalid_and_unsupported_statuses() -> None:
    """Distinguish invalid status values from undeclared success statuses."""
    invalid = _success("ok")
    invalid.http_status = cast(int, None)
    invalid_result = _validate(invalid, {"type": "string"})

    unsupported = _validate(_success("ok", status=201), {"type": "string"})

    assert isinstance(invalid_result, ValidationFailure)
    assert invalid_result.code == "invalid_status"
    assert invalid_result.operation_id == "GetValue"
    assert isinstance(unsupported, ValidationFailure)
    assert unsupported.code == "unsupported_status"


def test_validate_generated_response_requires_bodyless_204() -> None:
    """Represent a declared 204 as None and reject a body on that status."""
    success = _success(None, status=204)
    valid = _validate_generated_response(
        success=success,
        operation_id="GetValue",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
    )
    success.data = "unexpected"
    invalid = _validate_generated_response(
        success=success,
        operation_id="GetValue",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
    )

    assert isinstance(valid, ValidatedSuccess)
    assert valid.validated_model is None
    assert isinstance(invalid, ValidationFailure)
    assert invalid.code == "invalid_response"


def test_validate_generated_response_uses_safe_validation_messages() -> None:
    """Do not expose rejected response values in validation failures."""
    secret_value = "private-response-value"

    result = _validate(_success({"value": secret_value}), {"type": "string"})

    assert isinstance(result, ValidationFailure)
    assert result.code == "invalid_response"
    assert secret_value not in result.message


def test_validate_generated_response_applies_exactly_one_original_oneof_branch() -> (
    None
):
    """Reject overlapping branches even when strict extra handling separates them."""
    schema = {
        "oneOf": [
            {
                "type": "object",
                "properties": {"name": {"type": "string"}},
            },
            {
                "type": "object",
                "properties": {"count": {"type": "integer"}},
            },
        ]
    }

    ambiguous = _validate(_success({"name": "pilot"}), schema)
    unique_schema = {
        "oneOf": [
            {
                "type": "object",
                "properties": {"name": {"type": "string"}},
                "required": ["name"],
            },
            {
                "type": "object",
                "properties": {"count": {"type": "integer"}},
                "required": ["count"],
            },
        ]
    }
    unique = _validate(_success({"name": "pilot"}), unique_schema)

    assert isinstance(ambiguous, ValidationFailure)
    assert ambiguous.code == "invalid_response"
    assert isinstance(unique, ValidatedSuccess)
    assert unique.validated_model == {"name": "pilot"}


def test_validate_generated_response_checks_unique_items_by_json_equality() -> None:
    """Treat integer and float JSON numbers as equal for array uniqueness."""
    schema = {
        "type": "array",
        "items": {"type": "number"},
        "uniqueItems": True,
    }

    duplicate = _validate(_success([1, 1.0]), schema)
    unique = _validate(_success([1, 2]), schema)

    assert isinstance(duplicate, ValidationFailure)
    assert duplicate.code == "invalid_response"
    assert isinstance(unique, ValidatedSuccess)


def test_validate_generated_response_transforms_typed_extra_properties() -> None:
    """Keep schema-validated extras in the generated synthetic map field."""
    schema = {
        "type": "object",
        "properties": {
            "additional_properties": {"type": "string"},
            "id": {"type": "integer"},
        },
        "required": ["additional_properties", "id"],
        "additionalProperties": {"type": "string"},
    }

    result = _validate(
        _success(
            {
                "additional_properties": "declared",
                "id": 5,
                "description": "extra",
            }
        ),
        schema,
    )

    assert isinstance(result, ValidatedSuccess)
    assert result.validated_model == {
        "additional_properties": "declared",
        "id": 5,
        "additional_properties_2": {"description": "extra"},
    }


def test_validate_generated_response_rejects_undefined_extra_properties() -> None:
    """Reject extras when the schema omits an additional-properties schema."""
    result = _validate(
        _success({"id": 5, "extra": "not allowed"}),
        {
            "type": "object",
            "properties": {"id": {"type": "integer"}},
            "required": ["id"],
        },
    )

    assert isinstance(result, ValidationFailure)
    assert result.code == "invalid_response"


def test_validate_generated_response_applies_freelance_exception_shape() -> None:
    """Validate only the key and object shapes of freelance parameters."""
    schema = {
        "type": "object",
        "properties": {
            "configuration": {
                "type": "object",
                "properties": {
                    "parameters": {
                        "type": "object",
                        "additionalProperties": {
                            "oneOf": [
                                {
                                    "type": "object",
                                    "title": title,
                                    "properties": {title: {"type": "object"}},
                                }
                                for title in (
                                    "matcher",
                                    "options",
                                    "boolean",
                                    "corporation_item_delivery",
                                )
                            ],
                        },
                    }
                },
                "required": ["parameters"],
            }
        },
        "required": ["configuration"],
    }
    value = {
        "configuration": {
            "parameters": {"selector": {"unknown": [1, None, {"active": True}]}}
        }
    }
    success = _success(value)

    result = _validate(
        success,
        schema,
        operation_id="GetFreelanceJobsDetail",
    )

    assert isinstance(result, ValidatedSuccess)
    assert result.validated_model == value
    assert result.validated_model is not value


def test_validate_generated_response_applies_corporation_opaque_json_exception() -> (
    None
):
    """Preserve the approved JSON value without checking its inner schema."""
    schema = {
        "type": "object",
        "properties": {
            "configuration": {
                "oneOf": [{"type": "string"} for _ in range(16)]
                + [
                    {
                        "type": "object",
                        "properties": {
                            "unknown": {
                                "type": "object",
                                "properties": {
                                    "data": {
                                        "description": "Opaque data.",
                                        "examples": [{"any": [1, None]}],
                                    }
                                },
                                "required": ["data"],
                            }
                        },
                        "required": ["unknown"],
                    }
                ]
            }
        },
        "required": ["configuration"],
    }
    value = {
        "configuration": {"unknown": {"data": {"any": [1, None, {"nested": True}]}}}
    }

    result = _validate(
        _success(value),
        schema,
        operation_id="GetCorporationsProjectsDetail",
    )

    assert isinstance(result, ValidatedSuccess)
    assert result.validated_model == value
    assert (
        result.validated_model["configuration"]["unknown"]["data"]
        is value["configuration"]["unknown"]["data"]
    )


def test_validate_generated_response_does_not_swallow_programming_errors() -> None:
    """Unexpected decoder failures remain visible to the caller."""
    success = _success(1)

    def broken_decoder(value: object) -> object:
        raise RuntimeError("unexpected decoder failure")

    with pytest.raises(RuntimeError, match="unexpected decoder failure"):
        _validate_generated_response(
            success=success,
            operation_id="GetValue",
            compatibility_date="2026-11-19",
            response_schemas={200: {"type": "integer"}},
            decoders={200: broken_decoder},
        )
