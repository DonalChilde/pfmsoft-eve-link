"""Derive immutable response-schema metadata for generated packages."""

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType
from typing import Literal, cast
from urllib.parse import unquote

from pfmsoft.eve_link.codegen.input import GenerationInput
from pfmsoft.eve_link.schema.models import EsiSchema
from pfmsoft.eve_link.schema.references import (
    SchemaReferenceError,
    resolve_reference_object,
    resolve_reference_target,
)

type FrozenJson = (
    str | int | float | bool | None | tuple[FrozenJson, ...] | Mapping[str, FrozenJson]
)

_REFERENCE_ANNOTATIONS = frozenset({"description", "example", "examples"})
_SCHEMA_MAP_KEYWORDS = (
    "$defs",
    "definitions",
    "dependentSchemas",
    "patternProperties",
    "properties",
)
_SCHEMA_SINGLE_KEYWORDS = (
    "additionalItems",
    "additionalProperties",
    "contains",
    "contentSchema",
    "else",
    "if",
    "items",
    "not",
    "propertyNames",
    "then",
    "unevaluatedItems",
    "unevaluatedProperties",
)
_SCHEMA_LIST_KEYWORDS = ("allOf", "anyOf", "oneOf", "prefixItems")
_METHODS = (
    "get",
    "put",
    "post",
    "delete",
    "options",
    "head",
    "patch",
    "trace",
)
_SUPPORTED_SUCCESS_STATUSES = frozenset({200, 201, 204})
_JSON_MEDIA_TYPE = "application/json"


@dataclass(frozen=True, slots=True, kw_only=True)
class ReferenceProvenance:
    """A source reference and its supported annotation siblings."""

    path: tuple[str, ...]
    reference: str
    sibling_annotations: Mapping[str, FrozenJson]

    def __post_init__(self) -> None:
        """Detach annotations from the caller-owned schema."""
        frozen = _freeze_json(self.sibling_annotations)
        if not isinstance(frozen, Mapping):
            raise SchemaReferenceError("Reference annotations must be an object")
        object.__setattr__(self, "sibling_annotations", frozen)


@dataclass(frozen=True, slots=True, kw_only=True)
class DereferencedSchema:
    """A deeply immutable schema with source-reference metadata."""

    schema: Mapping[str, FrozenJson]
    provenance: tuple[ReferenceProvenance, ...]

    def __post_init__(self) -> None:
        """Freeze schema data and provenance supplied to the metadata object."""
        frozen = _freeze_json(self.schema)
        if not isinstance(frozen, Mapping):
            raise SchemaReferenceError("Response schema must be an object")
        object.__setattr__(self, "schema", frozen)
        object.__setattr__(self, "provenance", tuple(self.provenance))


@dataclass(frozen=True, slots=True, kw_only=True)
class ResponseFieldMetadata:
    """One declared field on a top-level response object."""

    name: str
    required: bool
    schema: FrozenJson
    description: str | None

    def __post_init__(self) -> None:
        """Detach the field schema from caller-owned mappings."""
        object.__setattr__(self, "schema", _freeze_json(self.schema))


@dataclass(frozen=True, slots=True, kw_only=True)
class SuccessResponseSchema:
    """One supported success response declared by an operation."""

    operation_id: str
    tag: str
    status_code: int
    description: str | None
    media_type: str | None
    schema: Mapping[str, FrozenJson] | None
    fields: tuple[ResponseFieldMetadata, ...] = ()
    provenance: tuple[ReferenceProvenance, ...] = ()

    def __post_init__(self) -> None:
        """Detach nested response data from caller-owned mappings."""
        if self.schema is not None:
            frozen = _freeze_json(self.schema)
            if not isinstance(frozen, Mapping):
                raise SchemaReferenceError("Response schema must be an object")
            object.__setattr__(self, "schema", frozen)
        object.__setattr__(self, "fields", tuple(self.fields))
        object.__setattr__(self, "provenance", tuple(self.provenance))

    @property
    def model_name(self) -> str:
        """Return the stable operation-oriented public response type name."""
        return f"{self.operation_id}Response"


@dataclass(frozen=True, slots=True, kw_only=True)
class ResponseModelCandidate:
    """One operation-level response type built from its declared success shapes."""

    name: str
    operation_id: str
    tag: str
    responses: tuple[SuccessResponseSchema, ...]

    def __post_init__(self) -> None:
        """Store the status-specific shapes as an immutable sequence."""
        object.__setattr__(self, "responses", tuple(self.responses))


@dataclass(frozen=True, slots=True, kw_only=True)
class SchemaDiagnostic:
    """A generation issue tied to an operation when possible."""

    operation_id: str | None
    message: str
    kind: Literal["error", "skip"] = "error"
    schema_path: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True, kw_only=True)
class ResponseSchemaContext:
    """Immutable response metadata derived from one pinned schema."""

    compatibility_date: str
    responses: tuple[SuccessResponseSchema, ...]
    models: tuple[ResponseModelCandidate, ...]
    diagnostics: tuple[SchemaDiagnostic, ...]

    def __post_init__(self) -> None:
        """Store response metadata and diagnostics as immutable sequences."""
        object.__setattr__(self, "responses", tuple(self.responses))
        object.__setattr__(self, "models", tuple(self.models))
        object.__setattr__(self, "diagnostics", tuple(self.diagnostics))


def _freeze_json(value: object) -> FrozenJson:
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise SchemaReferenceError("Schema contains a non-JSON number")
        return value
    if isinstance(value, Mapping):
        mapping = cast(Mapping[object, object], value)
        frozen: dict[str, FrozenJson] = {}
        for key, item in mapping.items():
            if not isinstance(key, str):
                raise SchemaReferenceError("Schema contains a non-string key")
            frozen[key] = _freeze_json(item)
        return MappingProxyType(frozen)
    if isinstance(value, (list, tuple)):
        items = cast(Sequence[object], value)
        return tuple(_freeze_json(item) for item in items)
    raise SchemaReferenceError("Schema contains a non-JSON value")


def _as_object(value: object, *, label: str) -> Mapping[str, object]:
    if not isinstance(value, Mapping):
        raise SchemaReferenceError(f"{label} must be an object")
    mapping = cast(Mapping[object, object], value)
    if not all(isinstance(key, str) for key in mapping):
        raise SchemaReferenceError(f"{label} has a non-string key")
    return cast(Mapping[str, object], mapping)


def _walk_schema(
    *,
    root: Mapping[str, object],
    value: object,
    path: tuple[str, ...],
    active_references: tuple[str, ...],
    provenance: list[ReferenceProvenance],
) -> object:
    if isinstance(value, bool):
        return value
    schema = _as_object(value, label="Schema")
    if "$dynamicRef" in schema or "$recursiveRef" in schema:
        raise SchemaReferenceError("Unsupported dynamic schema reference")
    if "$id" in schema or "$schema" in schema:
        raise SchemaReferenceError("Unsupported schema scope or dialect")

    if "$ref" in schema:
        reference = schema["$ref"]
        if not isinstance(reference, str):
            raise SchemaReferenceError("Schema reference must be a string")
        try:
            decoded_reference = unquote(
                reference[1:], encoding="utf-8", errors="strict"
            )
        except UnicodeDecodeError as error:
            raise SchemaReferenceError("Invalid schema reference encoding") from error
        if not reference.startswith("#") or not decoded_reference.startswith(
            "/components/schemas/"
        ):
            raise SchemaReferenceError("Unsupported schema reference scope")
        if reference in active_references:
            raise SchemaReferenceError("Cyclic schema reference")
        siblings = {key: sibling for key, sibling in schema.items() if key != "$ref"}
        unsupported = set(siblings) - _REFERENCE_ANNOTATIONS
        if unsupported:
            names = ", ".join(sorted(unsupported))
            raise SchemaReferenceError(
                f"Unsupported schema reference sibling(s): {names}"
            )
        if "description" in siblings and not isinstance(siblings["description"], str):
            raise SchemaReferenceError("Reference description must be a string")
        if "examples" in siblings and not isinstance(
            siblings["examples"], (list, tuple)
        ):
            raise SchemaReferenceError("Reference examples must be an array")
        provenance.append(
            ReferenceProvenance(
                path=path,
                reference=reference,
                sibling_annotations=cast(Mapping[str, FrozenJson], siblings),
            )
        )
        target = resolve_reference_target(
            root,
            reference=reference,
            reject_schema_scopes=True,
        )
        return _walk_schema(
            root=root,
            value=target,
            path=path,
            active_references=(*active_references, reference),
            provenance=provenance,
        )

    result = dict(schema)
    for keyword in _SCHEMA_MAP_KEYWORDS:
        if keyword not in schema:
            continue
        child_value = schema[keyword]
        children = _as_object(child_value, label=f"Schema {keyword}")
        result[keyword] = {
            name: _walk_schema(
                root=root,
                value=child_schema,
                path=(*path, keyword, name),
                active_references=active_references,
                provenance=provenance,
            )
            for name, child_schema in children.items()
        }

    for keyword in _SCHEMA_SINGLE_KEYWORDS:
        if keyword not in schema:
            continue
        child_value = schema[keyword]
        if keyword == "items" and isinstance(child_value, (list, tuple)):
            result[keyword] = [
                _walk_schema(
                    root=root,
                    value=child_schema,
                    path=(*path, keyword, str(index)),
                    active_references=active_references,
                    provenance=provenance,
                )
                for index, child_schema in enumerate(child_value)
            ]
        else:
            result[keyword] = _walk_schema(
                root=root,
                value=child_value,
                path=(*path, keyword),
                active_references=active_references,
                provenance=provenance,
            )

    for keyword in _SCHEMA_LIST_KEYWORDS:
        if keyword not in schema:
            continue
        child_value = schema[keyword]
        if not isinstance(child_value, (list, tuple)):
            raise SchemaReferenceError(f"Schema {keyword} must be an array")
        result[keyword] = [
            _walk_schema(
                root=root,
                value=child_schema,
                path=(*path, keyword, str(index)),
                active_references=active_references,
                provenance=provenance,
            )
            for index, child_schema in enumerate(child_value)
        ]
    return result


def safe_dereference_schema(
    *, root: Mapping[str, object], schema: object
) -> DereferencedSchema:
    """Resolve schema references without dropping constraints or provenance.

    Only local ``#/components/schemas/...`` references and ``description``,
    ``example``, and ``examples`` siblings are supported. Other siblings,
    external references, schema scope changes, and cyclic references raise
    :class:`SchemaReferenceError`.
    """
    root = _as_object(root, label="OpenAPI document")
    references: list[ReferenceProvenance] = []
    try:
        resolved = _walk_schema(
            root=root,
            value=schema,
            path=(),
            active_references=(),
            provenance=references,
        )
        frozen = _freeze_json(resolved)
    except RecursionError as error:
        raise SchemaReferenceError("Cyclic or excessively deep schema") from error
    if not isinstance(frozen, Mapping):
        raise SchemaReferenceError("Response schema must be an object")
    return DereferencedSchema(
        schema=frozen,
        provenance=tuple(references),
    )


def _diagnostic(
    diagnostics: list[SchemaDiagnostic],
    *,
    operation_id: str | None,
    message: str,
    kind: Literal["error", "skip"] = "error",
    schema_path: tuple[str, ...] = (),
) -> None:
    diagnostics.append(
        SchemaDiagnostic(
            operation_id=operation_id,
            message=message,
            kind=kind,
            schema_path=schema_path,
        )
    )


def _skipped_schema_paths(
    schema: Mapping[str, FrozenJson],
) -> tuple[tuple[str, ...], ...]:
    skipped: list[tuple[str, ...]] = []

    def visit(value: object, *, path: tuple[str, ...]) -> None:
        if isinstance(value, bool):
            return
        current = _as_object(value, label="Response schema")
        additional = current.get("additionalProperties")
        if additional is True:
            skipped.append((*path, "additionalProperties"))
        for keyword in _SCHEMA_MAP_KEYWORDS:
            if keyword not in current:
                continue
            children = _as_object(current[keyword], label=f"Schema {keyword}")
            for name, child in children.items():
                visit(child, path=(*path, keyword, name))
        for keyword in _SCHEMA_SINGLE_KEYWORDS:
            if keyword not in current:
                continue
            children = current[keyword]
            if keyword == "items" and isinstance(children, (list, tuple)):
                for index, child in enumerate(children):
                    visit(child, path=(*path, keyword, str(index)))
            else:
                visit(children, path=(*path, keyword))
        for keyword in _SCHEMA_LIST_KEYWORDS:
            if keyword not in current:
                continue
            children = current[keyword]
            if not isinstance(children, (list, tuple)):
                continue
            for index, child in enumerate(children):
                visit(child, path=(*path, keyword, str(index)))

    try:
        visit(schema, path=())
    except RecursionError as error:
        raise SchemaReferenceError(
            "Cyclic or excessively deep response schema"
        ) from error
    return tuple(sorted(skipped))


def _response_fields(
    *,
    schema: Mapping[str, FrozenJson],
    provenance: tuple[ReferenceProvenance, ...],
) -> tuple[ResponseFieldMetadata, ...]:
    if "properties" not in schema:
        return ()
    properties_value = schema["properties"]
    properties = _as_object(properties_value, label="Response object properties")
    required_value = schema.get("required", ())
    if not isinstance(required_value, (list, tuple)) or not all(
        isinstance(name, str) for name in required_value
    ):
        raise SchemaReferenceError("Response object required fields must be strings")
    required = frozenset(required_value)
    undeclared_required = required - properties.keys()
    if undeclared_required:
        names = ", ".join(sorted(undeclared_required))
        raise SchemaReferenceError(
            f"Response object requires undeclared field(s): {names}"
        )
    annotations_by_path = {item.path: item.sibling_annotations for item in provenance}

    fields: list[ResponseFieldMetadata] = []
    for name in sorted(properties):
        field_schema = properties[name]
        field_mapping = (
            _as_object(field_schema, label=f"Response field {name}")
            if isinstance(field_schema, Mapping)
            else None
        )
        sibling_annotations = annotations_by_path.get(("properties", name), {})
        description = sibling_annotations.get(
            "description",
            None if field_mapping is None else field_mapping.get("description"),
        )
        if description is not None and not isinstance(description, str):
            raise SchemaReferenceError(
                f"Response field {name} description must be a string"
            )
        fields.append(
            ResponseFieldMetadata(
                name=name,
                required=name in required,
                schema=cast(FrozenJson, field_schema),
                description=description,
            )
        )
    return tuple(fields)


def analyze_response_schemas(
    *, schema: EsiSchema | GenerationInput
) -> ResponseSchemaContext:
    """Extract supported success response schemas from raw schema when available.

    Already-dereferenced input is supported, but source reference details lost
    before it reached this function cannot be recovered.
    """
    source = (
        schema.raw_schema
        if schema.raw_schema is not None
        else schema.dereferenced_schema
    )
    root = _as_object(source, label="OpenAPI document")
    paths = _as_object(root.get("paths"), label="OpenAPI paths")
    responses: list[SuccessResponseSchema] = []
    diagnostics: list[SchemaDiagnostic] = []
    seen_operation_ids: set[str] = set()

    for path in sorted(paths):
        try:
            path_item = resolve_reference_object(
                root,
                value=paths[path],
                reject_schema_scopes=True,
            )
        except SchemaReferenceError as error:
            _diagnostic(
                diagnostics,
                operation_id=None,
                message=f"Path {path!r}: {error}",
            )
            continue

        for method in _METHODS:
            operation_value = path_item.get(method)
            if operation_value is None:
                continue
            try:
                operation = _as_object(
                    operation_value, label=f"Operation {method.upper()} {path}"
                )
            except SchemaReferenceError as error:
                _diagnostic(diagnostics, operation_id=None, message=str(error))
                continue
            operation_id = operation.get("operationId")
            if not isinstance(operation_id, str) or not operation_id.strip():
                _diagnostic(
                    diagnostics,
                    operation_id=None,
                    message=f"Operation {method.upper()} {path} has no operationId",
                )
                continue
            if not f"{operation_id}Response".isidentifier():
                _diagnostic(
                    diagnostics,
                    operation_id=operation_id,
                    message="Operation ID cannot form a Python response type name",
                )
                continue
            if operation_id in seen_operation_ids:
                responses = [
                    response
                    for response in responses
                    if response.operation_id != operation_id
                ]
                _diagnostic(
                    diagnostics,
                    operation_id=operation_id,
                    message="Duplicate operation ID",
                )
                continue
            seen_operation_ids.add(operation_id)
            tags = operation.get("tags")
            tag = (
                tags[0]
                if isinstance(tags, (list, tuple))
                and tags
                and isinstance(tags[0], str)
                and tags[0].strip()
                else "General"
            )
            declared_responses = operation.get("responses")
            try:
                declared_responses = _as_object(
                    declared_responses, label="Operation response map"
                )
            except SchemaReferenceError as error:
                _diagnostic(
                    diagnostics,
                    operation_id=operation_id,
                    message=f"Invalid operation response map: {error}",
                )
                continue

            response_count = len(responses)
            diagnostic_count = len(diagnostics)
            for status_text in sorted(declared_responses):
                if not status_text.isascii():
                    continue
                if status_text == "2XX":
                    _diagnostic(
                        diagnostics,
                        operation_id=operation_id,
                        message="Unsupported success status 2XX",
                    )
                    continue
                if not status_text.isdecimal():
                    continue
                if len(status_text) != 3:
                    if status_text.startswith("2"):
                        _diagnostic(
                            diagnostics,
                            operation_id=operation_id,
                            message=f"Invalid success status {status_text}",
                        )
                    continue
                status_code = int(status_text)
                if not 200 <= status_code <= 299:
                    continue
                if status_code not in _SUPPORTED_SUCCESS_STATUSES:
                    _diagnostic(
                        diagnostics,
                        operation_id=operation_id,
                        message=f"Unsupported success status {status_text}",
                    )
                    continue
                try:
                    response = resolve_reference_object(
                        root,
                        value=declared_responses[status_text],
                    )
                    description = response.get("description")
                    if description is not None and not isinstance(description, str):
                        raise SchemaReferenceError(
                            "Response description must be a string"
                        )
                    if status_code == 204:
                        responses.append(
                            SuccessResponseSchema(
                                operation_id=operation_id,
                                tag=tag,
                                status_code=status_code,
                                description=description,
                                media_type=None,
                                schema=None,
                            )
                        )
                        continue
                    content = _as_object(
                        response.get("content"),
                        label=f"Response {status_text} content",
                    )
                    if set(content) != {_JSON_MEDIA_TYPE}:
                        raise SchemaReferenceError(
                            f"Response {status_text} must declare only "
                            f"{_JSON_MEDIA_TYPE}"
                        )
                    media = _as_object(
                        content[_JSON_MEDIA_TYPE],
                        label=f"Response {status_text} media type",
                    )
                    if "schema" not in media:
                        raise SchemaReferenceError(
                            f"Response {status_text} has no JSON schema"
                        )
                    dereferenced = safe_dereference_schema(
                        root=root,
                        schema=media["schema"],
                    )
                    skipped_paths = _skipped_schema_paths(dereferenced.schema)
                    if skipped_paths:
                        for path in skipped_paths:
                            _diagnostic(
                                diagnostics,
                                operation_id=operation_id,
                                message="Schema with additionalProperties: true "
                                "is not supported",
                                kind="skip",
                                schema_path=path,
                            )
                        continue
                    responses.append(
                        SuccessResponseSchema(
                            operation_id=operation_id,
                            tag=tag,
                            status_code=status_code,
                            description=description,
                            media_type=_JSON_MEDIA_TYPE,
                            schema=dereferenced.schema,
                            fields=_response_fields(
                                schema=dereferenced.schema,
                                provenance=dereferenced.provenance,
                            ),
                            provenance=dereferenced.provenance,
                        )
                    )
                except SchemaReferenceError as error:
                    _diagnostic(
                        diagnostics,
                        operation_id=operation_id,
                        message=f"Response {status_text}: {error}",
                    )
            if (
                len(responses) == response_count
                and len(diagnostics) == diagnostic_count
            ):
                _diagnostic(
                    diagnostics,
                    operation_id=operation_id,
                    message="Operation has no supported success response",
                )

    responses.sort(key=lambda item: (item.tag, item.operation_id, item.status_code))
    invalid_operations = {
        item.operation_id for item in diagnostics if item.operation_id is not None
    }
    response_groups: dict[str, list[SuccessResponseSchema]] = {}
    for response in responses:
        response_groups.setdefault(response.operation_id, []).append(response)
    models = tuple(
        ResponseModelCandidate(
            name=f"{operation_id}Response",
            operation_id=operation_id,
            tag=group[0].tag,
            responses=tuple(group),
        )
        for operation_id, group in sorted(
            response_groups.items(),
            key=lambda item: (item[1][0].tag, item[0]),
        )
        if operation_id not in invalid_operations
    )

    return ResponseSchemaContext(
        compatibility_date=schema.compatibility_date,
        responses=tuple(responses),
        models=models,
        diagnostics=tuple(
            sorted(
                diagnostics,
                key=lambda item: (
                    item.operation_id or "",
                    item.message,
                    item.schema_path,
                ),
            )
        ),
    )
