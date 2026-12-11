"""Build a typed operation identity index for the eve-link rewrite.

This index does not yet normalize parameter, body, security, or response metadata.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from types import MappingProxyType
from typing import Literal

import msgspec

type HttpMethod = Literal[
    "GET", "PUT", "POST", "DELETE", "OPTIONS", "HEAD", "PATCH", "TRACE"
]


class SchemaIndexError(ValueError):
    """The schema cannot produce a complete operation identity index."""


@dataclass(frozen=True, slots=True, kw_only=True)
class OperationIdentity:
    """The schema-defined identity of an ESI operation."""

    operation_id: str
    method: HttpMethod
    path: str


@dataclass(frozen=True, slots=True, kw_only=True)
class OperationIndex:
    """Immutable operation identities for one compatibility-date snapshot."""

    compatibility_date: str
    operations: Mapping[str, OperationIdentity]

    def __post_init__(self) -> None:
        """Detach the index from the caller's mapping."""
        object.__setattr__(self, "operations", MappingProxyType(dict(self.operations)))


class _Info(msgspec.Struct):
    version: str


class _Document(msgspec.Struct):
    openapi: str
    info: _Info
    paths: dict[str, object]


class _Operation(msgspec.Struct):
    operation_id: str = msgspec.field(name="operationId")


class _PathItem(msgspec.Struct):
    get: _Operation | msgspec.UnsetType = msgspec.UNSET
    put: _Operation | msgspec.UnsetType = msgspec.UNSET
    post: _Operation | msgspec.UnsetType = msgspec.UNSET
    delete: _Operation | msgspec.UnsetType = msgspec.UNSET
    options: _Operation | msgspec.UnsetType = msgspec.UNSET
    head: _Operation | msgspec.UnsetType = msgspec.UNSET
    patch: _Operation | msgspec.UnsetType = msgspec.UNSET
    trace: _Operation | msgspec.UnsetType = msgspec.UNSET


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


def _validate_date(value: str) -> None:
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise SchemaIndexError("Invalid schema compatibility date") from exc
    if parsed.isoformat() != value:
        raise SchemaIndexError("Invalid schema compatibility date")


def _path_item(value: object) -> _PathItem:
    try:
        raw = msgspec.convert(value, type=dict[str, object], strict=True)
        if "$ref" in raw:
            raise SchemaIndexError(
                "Path-item references must be resolved before indexing"
            )
        if any(
            key not in _PATH_ITEM_FIELDS and not key.startswith("x-") for key in raw
        ):
            raise SchemaIndexError("Invalid path-item field")
        return msgspec.convert(raw, type=_PathItem, strict=True)
    except msgspec.ValidationError as exc:
        raise SchemaIndexError("Invalid path-item operation metadata") from exc


def build_operation_index(schema: object) -> OperationIndex:
    """Extract operation identities from an OpenAPI 3 schema.

    Path-item references must already be resolved. Other schema metadata is not
    interpreted by this index. Unknown or duplicate operation IDs cannot be silently
    omitted. The returned identities do not retain mutable data from the input.
    """
    try:
        document = msgspec.convert(schema, type=_Document, strict=True)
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
        item = _path_item(value)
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
            operations[operation_id] = OperationIdentity(
                operation_id=operation_id, method=method, path=path
            )
    return OperationIndex(
        compatibility_date=document.info.version,
        operations=operations,
    )
