"""Build a typed operation index for the eve-link rewrite.

Parameter schemas retain their keywords and nested references for later validation.
Declared rate-limit groups and window specifications are indexed without enforcing
capacity. Body, security, and most response metadata are not yet normalized.
"""

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from types import MappingProxyType
from typing import Literal, cast

import msgspec

from pfmsoft.eve_link.schema.references import (
    SchemaReferenceError,
    resolve_reference_object,
)

type HttpMethod = Literal[
    "GET", "PUT", "POST", "DELETE", "OPTIONS", "HEAD", "PATCH", "TRACE"
]
type ParameterLocation = Literal["path", "query", "header"]
type PaginationMetadata = Literal["x-pages", "cursor", "from-id", "undetermined"]
type FrozenJson = (
    str | int | float | bool | None | tuple[FrozenJson, ...] | Mapping[str, FrozenJson]
)


class SchemaIndexError(ValueError):
    """The schema cannot produce the requested operation metadata."""


def _freeze_json(value: object) -> FrozenJson:
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise SchemaIndexError("Schema contains a non-JSON number")
        return value
    if isinstance(value, Mapping):
        mapping = cast(Mapping[object, object], value)
        frozen: dict[str, FrozenJson] = {}
        for key, item in mapping.items():
            if not isinstance(key, str):
                raise SchemaIndexError("Schema has a non-string key")
            frozen[key] = _freeze_json(item)
        return MappingProxyType(frozen)
    if isinstance(value, (list, tuple)):
        return tuple(_freeze_json(item) for item in cast(Sequence[object], value))
    raise SchemaIndexError("Schema contains a non-JSON value")


def _freeze_schema(schema: Mapping[str, object]) -> Mapping[str, FrozenJson]:
    try:
        return MappingProxyType(
            {key: _freeze_json(value) for key, value in schema.items()}
        )
    except RecursionError as exc:
        raise SchemaIndexError("Schema is cyclic or too deeply nested") from exc


@dataclass(frozen=True, slots=True, kw_only=True)
class ParameterMetadata:
    """A resolved parameter definition and its immutable schema keywords."""

    name: str
    location: ParameterLocation
    required: bool
    style: str
    explode: bool
    allow_reserved: bool
    allow_empty_value: bool
    schema: Mapping[str, FrozenJson]

    def __post_init__(self) -> None:
        """Detach nested schema values from caller-owned objects."""
        object.__setattr__(self, "schema", _freeze_schema(self.schema))


@dataclass(frozen=True, slots=True, kw_only=True)
class RateLimitMetadata:
    """Schema-declared group, capacity, and original window specification."""

    group: str
    max_tokens: int
    window_size: str

    @property
    def window_duration(self) -> timedelta:
        """Interpret documented integer minute or hour windows on demand.

        Unsupported or unrepresentable windows raise SchemaIndexError without
        preventing access to the original schema metadata.
        """
        digits, unit = self.window_size[:-1], self.window_size[-1:]
        if unit not in {"m", "h"} or not digits.isascii() or not digits.isdecimal():
            raise SchemaIndexError("Unsupported rate-limit window")
        digits = digits.lstrip("0") or "0"
        if digits == "0" or len(digits) > 13:
            raise SchemaIndexError("Invalid or unrepresentable rate-limit window")
        try:
            value = int(digits)
            return timedelta(minutes=value) if unit == "m" else timedelta(hours=value)
        except OverflowError as error:
            raise SchemaIndexError("Unrepresentable rate-limit window") from error


@dataclass(frozen=True, slots=True, kw_only=True)
class OperationIdentity:
    """The schema-defined identity and parameters of an ESI operation."""

    operation_id: str
    method: HttpMethod
    path: str
    parameters: tuple[ParameterMetadata, ...] = ()
    pagination: PaginationMetadata = "undetermined"
    rate_limit: RateLimitMetadata | None = None
    request_body_required: bool = False
    request_body_schema: Mapping[str, FrozenJson] | None = None


@dataclass(frozen=True, slots=True, kw_only=True)
class OperationIndex:
    """Immutable operation metadata and its compatibility-date schema snapshot."""

    compatibility_date: str
    operations: Mapping[str, OperationIdentity]
    schema_document: Mapping[str, FrozenJson]

    def __post_init__(self) -> None:
        """Detach the index and schema document from caller-owned objects."""
        object.__setattr__(self, "operations", MappingProxyType(dict(self.operations)))
        object.__setattr__(
            self, "schema_document", _freeze_schema(self.schema_document)
        )

    def resolve_schema_reference(
        self, *, reference: str, reject_schema_scopes: bool = False
    ) -> Mapping[str, FrozenJson]:
        """Resolve a local schema reference against this index's pinned document.

        Nested references remain intact. Invalid, external, cyclic, or ambiguous
        reference chains raise SchemaReferenceError. Set ``reject_schema_scopes``
        when schema-resource or dialect boundaries are unsupported.
        """
        resolved = resolve_reference_object(
            self.schema_document,
            value={"$ref": reference},
            reject_schema_scopes=reject_schema_scopes,
        )
        return _freeze_schema(resolved)


class _Info(msgspec.Struct):
    version: str


class _Document(msgspec.Struct):
    openapi: str
    info: _Info
    paths: dict[str, object]


class _RateLimit(msgspec.Struct):
    group: str
    max_tokens: int = msgspec.field(name="max-tokens")
    window_size: str = msgspec.field(name="window-size")


class _Operation(msgspec.Struct):
    operation_id: str = msgspec.field(name="operationId")
    parameters: list[object] | msgspec.UnsetType = msgspec.UNSET
    responses: dict[str, object] | msgspec.UnsetType = msgspec.UNSET
    pagination: object = msgspec.field(name="x-pagination", default=msgspec.UNSET)
    rate_limit: object = msgspec.field(name="x-rate-limit", default=msgspec.UNSET)
    request_body: dict[str, object] | msgspec.UnsetType = msgspec.field(
        name="requestBody",
        default=msgspec.UNSET,
    )


class _PathItem(msgspec.Struct):
    parameters: list[object] | msgspec.UnsetType = msgspec.UNSET
    get: _Operation | msgspec.UnsetType = msgspec.UNSET
    put: _Operation | msgspec.UnsetType = msgspec.UNSET
    post: _Operation | msgspec.UnsetType = msgspec.UNSET
    delete: _Operation | msgspec.UnsetType = msgspec.UNSET
    options: _Operation | msgspec.UnsetType = msgspec.UNSET
    head: _Operation | msgspec.UnsetType = msgspec.UNSET
    patch: _Operation | msgspec.UnsetType = msgspec.UNSET
    trace: _Operation | msgspec.UnsetType = msgspec.UNSET


class _Parameter(msgspec.Struct, kw_only=True):
    name: str
    location: ParameterLocation = msgspec.field(name="in")
    schema: dict[str, object]
    required: bool = False
    style: str | msgspec.UnsetType = msgspec.UNSET
    explode: bool | msgspec.UnsetType = msgspec.UNSET
    allow_reserved: bool = msgspec.field(name="allowReserved", default=False)
    allow_empty_value: bool = msgspec.field(name="allowEmptyValue", default=False)


_PATH_ITEM_FIELDS = frozenset(
    {
        "$ref",
        "summary",
        "description",
        "servers",
        "parameters",
        "get",
        "put",
        "post",
        "delete",
        "options",
        "head",
        "patch",
        "trace",
    }
)
_DEFAULT_STYLE: dict[ParameterLocation, str] = {
    "path": "simple",
    "query": "form",
    "header": "simple",
}
_ALLOWED_STYLES: dict[ParameterLocation, frozenset[str]] = {
    "path": frozenset({"matrix", "label", "simple"}),
    "query": frozenset({"form", "spaceDelimited", "pipeDelimited", "deepObject"}),
    "header": frozenset({"simple"}),
}


def _validate_date(value: str) -> None:
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise SchemaIndexError("Invalid schema compatibility date") from exc
    if parsed.isoformat() != value:
        raise SchemaIndexError("Invalid schema compatibility date")


def _path_item(root: object, *, value: object) -> _PathItem:
    try:
        raw = resolve_reference_object(root, value=value)
        if any(
            key not in _PATH_ITEM_FIELDS and not key.startswith("x-") for key in raw
        ):
            raise SchemaIndexError("Invalid path-item field")
        return msgspec.convert(raw, type=_PathItem, strict=True)
    except (msgspec.ValidationError, SchemaReferenceError) as exc:
        raise SchemaIndexError("Invalid path-item operation metadata") from exc


def _parameters(
    root: object, values: list[object] | msgspec.UnsetType
) -> dict[tuple[ParameterLocation, str], ParameterMetadata]:
    if isinstance(values, msgspec.UnsetType):
        return {}
    parameters: dict[tuple[ParameterLocation, str], ParameterMetadata] = {}
    for value in values:
        try:
            raw = resolve_reference_object(root, value=value)
            if "content" in raw:
                raise SchemaIndexError("Content-based parameters are not supported")
            parameter = msgspec.convert(raw, type=_Parameter, strict=True)
        except (SchemaReferenceError, msgspec.ValidationError) as exc:
            raise SchemaIndexError("Invalid parameter metadata") from exc

        location = parameter.location
        if not parameter.name.strip() or (
            location == "path" and not parameter.required
        ):
            raise SchemaIndexError("Invalid parameter name or required flag")
        if location != "query" and (
            parameter.allow_reserved or parameter.allow_empty_value
        ):
            raise SchemaIndexError("Query-only parameter option on another location")
        style = (
            _DEFAULT_STYLE[location]
            if isinstance(parameter.style, msgspec.UnsetType)
            else parameter.style
        )
        if style not in _ALLOWED_STYLES[location]:
            raise SchemaIndexError("Invalid parameter serialization style")
        explode = (
            style == "form"
            if isinstance(parameter.explode, msgspec.UnsetType)
            else parameter.explode
        )
        name_key = parameter.name.casefold() if location == "header" else parameter.name
        key = (location, name_key)
        if key in parameters:
            raise SchemaIndexError("Duplicate parameter definition")
        parameters[key] = ParameterMetadata(
            name=parameter.name,
            location=location,
            required=parameter.required,
            style=style,
            explode=explode,
            allow_reserved=parameter.allow_reserved,
            allow_empty_value=parameter.allow_empty_value,
            schema=_freeze_schema(parameter.schema),
        )
    return parameters


def _pagination(
    root: object,
    responses: dict[str, object] | msgspec.UnsetType,
    extension: object = msgspec.UNSET,
) -> PaginationMetadata:
    explicit: PaginationMetadata | None = None
    if not isinstance(extension, msgspec.UnsetType):
        if extension not in {"cursor", "from-id"}:
            raise SchemaIndexError("Invalid explicit pagination metadata")
        explicit = cast(PaginationMetadata, extension)
    if isinstance(responses, msgspec.UnsetType) or "200" not in responses:
        return explicit or "undetermined"
    try:
        response = resolve_reference_object(root, value=responses["200"])
        if "headers" not in response:
            return explicit or "undetermined"
        headers = msgspec.convert(
            response["headers"], type=dict[str, object], strict=True
        )
        matches = [
            value for name, value in headers.items() if name.casefold() == "x-pages"
        ]
        if len(matches) > 1:
            raise SchemaIndexError("Duplicate X-Pages response headers")
        if not matches:
            return explicit or "undetermined"
        resolve_reference_object(root, value=matches[0])
    except (msgspec.ValidationError, SchemaReferenceError) as exc:
        raise SchemaIndexError("Invalid pagination response metadata") from exc
    if explicit is not None:
        raise SchemaIndexError("Conflicting pagination metadata")
    return "x-pages"


def _rate_limit(value: object) -> RateLimitMetadata | None:
    if isinstance(value, msgspec.UnsetType):
        return None
    try:
        declared = msgspec.convert(value, type=_RateLimit, strict=True)
    except msgspec.ValidationError as exc:
        raise SchemaIndexError("Invalid rate-limit metadata") from exc
    if (
        not declared.group.strip()
        or declared.max_tokens <= 0
        or not declared.window_size.strip()
    ):
        raise SchemaIndexError("Invalid rate-limit metadata")
    return RateLimitMetadata(
        group=declared.group,
        max_tokens=declared.max_tokens,
        window_size=declared.window_size,
    )


def _request_body_schema(
    root: object,
    request_body: Mapping[str, object],
) -> Mapping[str, FrozenJson] | None:
    try:
        resolved = resolve_reference_object(root, value=request_body)
        content_value = resolved.get("content")
        try:
            content = msgspec.convert(
                content_value, type=dict[str, object], strict=True
            )
        except msgspec.ValidationError as exc:
            raise SchemaIndexError("Invalid request body content") from exc
        media_value = content.get("application/json")
        if media_value is None:
            return None
        if not isinstance(media_value, Mapping) or "schema" not in media_value:
            raise SchemaIndexError("Invalid application/json request body schema")
        try:
            media = msgspec.convert(media_value, type=dict[str, object], strict=True)
        except msgspec.ValidationError as exc:
            raise SchemaIndexError(
                "Invalid application/json request body schema"
            ) from exc
        schema_value = media["schema"]
        if not isinstance(schema_value, Mapping):
            raise SchemaIndexError("Invalid application/json request body schema")
        try:
            schema_object = msgspec.convert(
                schema_value, type=dict[str, object], strict=True
            )
        except msgspec.ValidationError as exc:
            raise SchemaIndexError(
                "Invalid application/json request body schema"
            ) from exc
        return _freeze_schema(resolve_reference_object(root, value=schema_object))
    except SchemaReferenceError as error:
        raise SchemaIndexError("Invalid request body reference") from error


def build_operation_index(schema: object) -> OperationIndex:
    """Extract operation identities and parameters from an OpenAPI 3 schema.

    Local path-item and parameter reference chains are resolved. Parameter schema
    keywords and nested references are preserved for later validation against the
    pinned document. Declared rate-limit fields are retained for later admission;
    their window text is not interpreted here. Unknown or duplicate operation IDs
    cannot be silently omitted. Returned metadata does not retain mutable input.
    """
    try:
        raw_document = msgspec.convert(schema, type=dict[str, object], strict=True)
        snapshot = _freeze_schema(raw_document)
        document = msgspec.convert(snapshot, type=_Document, strict=True)
    except msgspec.ValidationError as exc:
        raise SchemaIndexError("Invalid OpenAPI schema metadata") from exc

    if not document.openapi.startswith("3."):
        raise SchemaIndexError("An OpenAPI 3 schema is required")
    _validate_date(document.info.version)
    operations: dict[str, OperationIdentity] = {}
    for path, value in document.paths.items():
        if path.startswith("x-"):
            continue
        if not path.startswith("/"):
            raise SchemaIndexError("Invalid OpenAPI path")
        item = _path_item(snapshot, value=value)
        inherited_parameters = _parameters(snapshot, item.parameters)
        methods: tuple[tuple[HttpMethod, _Operation | msgspec.UnsetType], ...] = (
            ("GET", item.get),
            ("PUT", item.put),
            ("POST", item.post),
            ("DELETE", item.delete),
            ("OPTIONS", item.options),
            ("HEAD", item.head),
            ("PATCH", item.patch),
            ("TRACE", item.trace),
        )
        for method, operation in methods:
            if isinstance(operation, msgspec.UnsetType):
                continue
            operation_id = operation.operation_id
            if not operation_id.strip() or operation_id in operations:
                raise SchemaIndexError("Missing or duplicate operation ID")
            parameters = inherited_parameters | _parameters(
                snapshot, operation.parameters
            )
            pagination = _pagination(
                snapshot, operation.responses, operation.pagination
            )
            if pagination == "undetermined" and any(
                parameter.location == "query" and parameter.name == "from_id"
                for parameter in parameters.values()
            ):
                pagination = "from-id"
            operations[operation_id] = OperationIdentity(
                operation_id=operation_id,
                method=method,
                path=path,
                parameters=tuple(parameters.values()),
                pagination=pagination,
                rate_limit=_rate_limit(operation.rate_limit),
                request_body_required=(
                    False
                    if isinstance(operation.request_body, msgspec.UnsetType)
                    else bool(operation.request_body.get("required", False))
                ),
                request_body_schema=(
                    None
                    if isinstance(operation.request_body, msgspec.UnsetType)
                    else _request_body_schema(snapshot, operation.request_body)
                ),
            )
    return OperationIndex(
        compatibility_date=document.info.version,
        operations=operations,
        schema_document=snapshot,
    )
