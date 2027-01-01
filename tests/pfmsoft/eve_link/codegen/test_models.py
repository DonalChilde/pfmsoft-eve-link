"""Tests for generated response-model modules."""

import runpy
from pathlib import Path
from typing import cast

import msgspec
import pytest

from pfmsoft.eve_link.codegen.models import (
    ModelGenerationError,
    generate_response_models,
)
from pfmsoft.eve_link.codegen.schema import (
    ResponseSchemaContext,
    analyze_response_schemas,
)
from pfmsoft.eve_link.schema.models import EsiSchema


def _response_context(
    schema: dict[str, object],
) -> ResponseSchemaContext:
    """Analyze a small OpenAPI document for response-model tests."""
    esi_schema = EsiSchema(raw_schema=schema, dereferenced_schema=schema)
    return analyze_response_schemas(schema=esi_schema)


def _module_namespace(source: str, *, tmp_path: Path) -> dict[str, object]:
    generated_file = tmp_path / "items.py"
    generated_file.write_text(source, encoding="utf-8")
    return cast(
        dict[str, object],
        runpy.run_path(str(generated_file), run_name="generated.models.items"),
    )


def test_generate_response_models_supports_fields_nested_objects_and_maps(
    tmp_path: Path,
) -> None:
    """Generate strict frozen models with aliases, optional fields, and arrays."""
    root: dict[str, object] = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items/": {
                "get": {
                    "operationId": "GetItem",
                    "tags": ["Items"],
                    "responses": {
                        "200": {
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "display-name": {"type": "string"},
                                            "count": {
                                                "type": "integer",
                                                "nullable": True,
                                            },
                                            "optional-label": {"type": "string"},
                                            "enabled": {"type": "boolean"},
                                            "notes": {
                                                "type": "string",
                                                "nullable": True,
                                            },
                                            "kind": {
                                                "type": "string",
                                                "enum": ["simple", "complex"],
                                            },
                                            "tags": {
                                                "type": "array",
                                                "items": {"type": "string"},
                                                "uniqueItems": True,
                                            },
                                            "profile": {
                                                "$ref": "#/components/schemas/Profile"
                                            },
                                            "entries": {
                                                "type": "array",
                                                "items": {
                                                    "type": "object",
                                                    "properties": {
                                                        "label": {"type": "string"}
                                                    },
                                                    "required": ["label"],
                                                },
                                            },
                                            "attributes": {
                                                "type": "object",
                                                "additionalProperties": {
                                                    "type": "integer"
                                                },
                                            },
                                            "mapped": {
                                                "type": "object",
                                                "properties": {
                                                    "additional_properties": {
                                                        "type": "string"
                                                    }
                                                },
                                                "required": ["additional_properties"],
                                                "additionalProperties": {
                                                    "type": "integer"
                                                },
                                            },
                                            "empty_map": {
                                                "type": "object",
                                                "properties": {},
                                                "additionalProperties": {
                                                    "type": "integer"
                                                },
                                            },
                                        },
                                        "required": [
                                            "display-name",
                                            "enabled",
                                            "notes",
                                            "kind",
                                            "tags",
                                            "profile",
                                            "entries",
                                            "attributes",
                                            "mapped",
                                            "empty_map",
                                        ],
                                    }
                                }
                            }
                        }
                    },
                }
            }
        },
        "components": {
            "schemas": {
                "Profile": {
                    "type": "object",
                    "properties": {"display_name": {"type": "string"}},
                    "required": ["display_name"],
                }
            }
        },
    }

    generated = generate_response_models(context=_response_context(root))
    source = generated.files["models/items.py"]
    namespace = _module_namespace(source, tmp_path=tmp_path)
    model = cast(type[msgspec.Struct], namespace["GetItemResponse"])
    profile = cast(type[msgspec.Struct], namespace["Profile"])

    result = msgspec.convert(
        {
            "display-name": "example",
            "enabled": True,
            "notes": None,
            "kind": "simple",
            "tags": ["first"],
            "profile": {"display_name": "pilot"},
            "entries": [{"label": "first"}],
            "attributes": {"level": 3},
            "mapped": {
                "additional_properties": "declared",
                "additional_properties_2": {"score": 4},
            },
            "empty_map": {"level": 2},
        },
        type=model,
    )

    assert isinstance(result, model)
    assert result.display_name == "example"
    assert result.count is msgspec.UNSET
    assert result.optional_label is msgspec.UNSET
    assert result.notes is None
    assert result.tags == ["first"]
    assert result.profile == profile(display_name="pilot")
    assert result.entries[0].label == "first"
    assert result.attributes == {"level": 3}
    assert result.mapped.additional_properties == "declared"
    assert result.mapped.additional_properties_2 == {"score": 4}
    assert result.empty_map == {"level": 2}
    with pytest.raises(AttributeError):
        result.enabled = False
    with pytest.raises(msgspec.ValidationError, match="Expected `int`"):
        msgspec.convert(
            {
                "display-name": "example",
                "enabled": True,
                "notes": None,
                "kind": "simple",
                "tags": ["first"],
                "profile": {"display_name": "pilot"},
                "entries": [{"label": "first"}],
                "attributes": {"level": "wrong"},
                "mapped": {
                    "additional_properties": "declared",
                    "additional_properties_2": {"score": 4},
                },
                "empty_map": {"level": 2},
            },
            type=model,
        )
    with pytest.raises(msgspec.ValidationError, match="Object contains unknown"):
        msgspec.convert(
            {
                "display-name": "example",
                "enabled": True,
                "notes": None,
                "kind": "simple",
                "tags": ["first"],
                "profile": {"display_name": "pilot"},
                "entries": [],
                "attributes": {},
                "mapped": {
                    "additional_properties": "declared",
                    "additional_properties_2": {"score": 4},
                },
                "empty_map": {"level": 2},
                "unexpected": True,
            },
            type=model,
        )


def test_generate_response_models_produces_status_union_with_none(
    tmp_path: Path,
) -> None:
    """Represent a bodyless 204 alongside its modeled 200 response."""
    root: dict[str, object] = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items/": {
                "get": {
                    "operationId": "GetItems",
                    "tags": ["Items"],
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

    generated = generate_response_models(context=_response_context(root))
    namespace = _module_namespace(
        generated.files["models/items.py"],
        tmp_path=tmp_path,
    )
    model = cast(type[msgspec.Struct], namespace["GetItemsResponse"])

    assert msgspec.convert(None, type=model) is None
    result = msgspec.convert({"value": "ready"}, type=model)
    assert isinstance(result, msgspec.Struct)
    assert result.value == "ready"


def test_generate_response_models_rejects_unmodeled_keywords() -> None:
    """Fail rather than omit response constraints unsupported by the generator."""
    root: dict[str, object] = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items/": {
                "get": {
                    "operationId": "GetItems",
                    "responses": {
                        "200": {
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "string",
                                        "pattern": "^[a-z]+$",
                                    }
                                }
                            }
                        }
                    },
                }
            }
        },
    }

    with pytest.raises(ModelGenerationError, match="Unsupported schema keyword"):
        generate_response_models(context=_response_context(root))


def test_generate_response_models_rejects_colliding_tag_module_names() -> None:
    """Report when distinct ESI tags normalize to the same Python module."""
    root: dict[str, object] = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items/": {
                "get": {
                    "operationId": "GetItems",
                    "tags": ["A-B"],
                    "responses": {
                        "200": {
                            "content": {
                                "application/json": {"schema": {"type": "string"}}
                            }
                        }
                    },
                }
            },
            "/things/": {
                "get": {
                    "operationId": "GetThings",
                    "tags": ["A B"],
                    "responses": {
                        "200": {
                            "content": {
                                "application/json": {"schema": {"type": "string"}}
                            }
                        }
                    },
                }
            },
        },
    }

    with pytest.raises(ModelGenerationError, match="Tag module collision"):
        generate_response_models(context=_response_context(root))


def test_generate_response_models_reports_skipped_schemas() -> None:
    """Keep supported outputs while documenting skipped open-map schemas."""
    root: dict[str, object] = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items/": {
                "get": {
                    "operationId": "GetItems",
                    "tags": ["Items"],
                    "responses": {
                        "200": {
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "attributes": {
                                                "type": "object",
                                                "additionalProperties": True,
                                            }
                                        },
                                    }
                                }
                            }
                        }
                    },
                }
            },
            "/status/": {
                "get": {
                    "operationId": "GetStatus",
                    "tags": ["Status"],
                    "responses": {
                        "200": {
                            "content": {
                                "application/json": {"schema": {"type": "string"}}
                            }
                        }
                    },
                }
            },
        },
    }

    generated = generate_response_models(context=_response_context(root))

    package_init = generated.files["models/__init__.py"]
    assert "GetItems" in package_init
    assert "properties/attributes/additionalProperties" in package_init
    assert "models/items.py" not in generated.files
    assert "models/status.py" in generated.files
    with pytest.raises(TypeError):
        generated.files["models/extra.py"] = ""


def test_generate_response_models_rejects_invalid_unique_items() -> None:
    """Reject a malformed uniqueness declaration instead of ignoring it."""
    root: dict[str, object] = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items/": {
                "get": {
                    "operationId": "GetItems",
                    "responses": {
                        "200": {
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "array",
                                        "items": {"type": "string"},
                                        "uniqueItems": "yes",
                                    }
                                }
                            }
                        }
                    },
                }
            }
        },
    }

    with pytest.raises(ModelGenerationError, match="uniqueItems must be a boolean"):
        generate_response_models(context=_response_context(root))


def _corporation_project_schema(data_schema: dict[str, object]) -> dict[str, object]:
    """Build the pinned corporation-project exception shape."""
    unknown_branch: dict[str, object] = {
        "type": "object",
        "properties": {
            "unknown": {
                "type": "object",
                "properties": {"data": data_schema},
            }
        },
        "required": ["unknown"],
    }
    configuration_schema: dict[str, object] = {
        "oneOf": [{"type": "string"} for _ in range(16)] + [unknown_branch]
    }
    return {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/corporations/projects/": {
                "get": {
                    "operationId": "GetCorporationsProjectsDetail",
                    "tags": ["Corporation"],
                    "responses": {
                        "200": {
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "configuration": configuration_schema
                                        },
                                        "required": ["configuration"],
                                    }
                                }
                            }
                        }
                    },
                }
            }
        },
    }


def test_generate_response_models_preserves_approved_opaque_json_value(
    tmp_path: Path,
) -> None:
    """Preserve the one approved unconstrained value without validating its shape."""
    root = _corporation_project_schema(
        {
            "description": "Unstructured data.",
            "examples": [{"state": [1, None, {"active": True}]}],
        }
    )

    generated = generate_response_models(context=_response_context(root))
    source = generated.files["models/corporation.py"]
    namespace = _module_namespace(source, tmp_path=tmp_path)
    model = cast(
        type[msgspec.Struct], namespace["GetCorporationsProjectsDetailResponse"]
    )

    result = msgspec.convert(
        {
            "configuration": {
                "unknown": {
                    "data": {"state": [1, None, {"active": True}]},
                }
            }
        },
        type=model,
    )

    assert result.configuration.unknown.data == {"state": [1, None, {"active": True}]}
    assert (
        "configuration.oneOf[16].unknown.data" in generated.files["models/__init__.py"]
    )
    assert "without validating its inner shape" in source


def _freelance_detail_schema(
    *,
    variants: tuple[str, ...] = (
        "matcher",
        "options",
        "boolean",
        "corporation_item_delivery",
    ),
) -> dict[str, object]:
    """Build the approved freelance-parameters component and variant shape."""
    parameter_values = {
        "type": "object",
        "additionalProperties": {
            "oneOf": [
                {
                    "type": "object",
                    "title": name,
                    "properties": {name: {"type": "object"}},
                }
                for name in variants
            ],
        },
    }
    return {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/freelance-jobs/{job_id}/": {
                "get": {
                    "operationId": "GetFreelanceJobsDetail",
                    "tags": ["Freelance Jobs"],
                    "responses": {
                        "200": {
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/FreelanceJobsDetail"
                                    }
                                }
                            }
                        }
                    },
                }
            }
        },
        "components": {
            "schemas": {
                "FreelanceJobsDetail": {
                    "type": "object",
                    "properties": {
                        "configuration": {
                            "$ref": "#/components/schemas/FreelanceJobsDetailConfiguration"
                        }
                    },
                    "required": ["configuration"],
                },
                "FreelanceJobsDetailConfiguration": {
                    "type": "object",
                    "properties": {"parameters": parameter_values},
                    "required": ["parameters"],
                },
            }
        },
    }


def test_generate_response_models_uses_freelance_parameter_exception(
    tmp_path: Path,
) -> None:
    """Model freelance parameters as string-keyed arbitrary JSON objects."""
    generated = generate_response_models(
        context=_response_context(_freelance_detail_schema())
    )
    namespace = _module_namespace(
        generated.files["models/freelance_jobs.py"],
        tmp_path=tmp_path,
    )
    model = cast(type[msgspec.Struct], namespace["GetFreelanceJobsDetailResponse"])

    result = msgspec.convert(
        {
            "configuration": {
                "parameters": {"selector": {"arbitrary": [1, None, {"enabled": True}]}}
            }
        },
        type=model,
    )

    assert result.configuration.parameters == {
        "selector": {"arbitrary": [1, None, {"enabled": True}]}
    }
    assert (
        "FreelanceJobsDetailConfiguration.parameters"
        in generated.files["models/__init__.py"]
    )


def test_generate_response_models_rejects_changed_freelance_variant_shape() -> None:
    """Do not apply the exception if the pinned parameter variants change."""
    root = _freelance_detail_schema(variants=("matcher", "options"))

    with pytest.raises(
        ModelGenerationError,
        match="Freelance parameters exception no longer matches",
    ):
        generate_response_models(context=_response_context(root))


def test_generate_response_models_rejects_changed_opaque_json_shape() -> None:
    """Keep the reduced-validation exception tied to its inspected schema form."""
    root = _corporation_project_schema({"type": "string"})

    with pytest.raises(
        ModelGenerationError,
        match="GetCorporationsProjectsDetail response 200.*no longer matches",
    ):
        generate_response_models(context=_response_context(root))
