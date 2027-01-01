"""Resolve local OpenAPI reference objects without expanding recursive schemas."""

import re
from collections.abc import Mapping, Sequence
from typing import cast
from urllib.parse import unquote

import msgspec

_BAD_PERCENT_ESCAPE = re.compile(r"%(?![0-9a-fA-F]{2})")
_BAD_POINTER_ESCAPE = re.compile(r"~(?![01])")


class SchemaReferenceError(ValueError):
    """A local schema reference is invalid or cannot be resolved."""


def _pointer_target(
    root: object, reference: str, *, reject_schema_scopes: bool
) -> object:
    if not reference.startswith("#") or _BAD_PERCENT_ESCAPE.search(reference):
        raise SchemaReferenceError("Only valid local schema references are supported")
    try:
        pointer = unquote(reference[1:], encoding="utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise SchemaReferenceError("Invalid schema reference encoding") from exc
    if not pointer:
        return root
    if not pointer.startswith("/"):
        raise SchemaReferenceError("Invalid JSON pointer")

    current = root
    for escaped_token in pointer[1:].split("/"):
        if _BAD_POINTER_ESCAPE.search(escaped_token):
            raise SchemaReferenceError("Invalid JSON pointer escape")
        token = escaped_token.replace("~1", "/").replace("~0", "~")
        if isinstance(current, Mapping):
            mapping = cast(Mapping[object, object], current)
            if reject_schema_scopes and ("$id" in mapping or "$schema" in mapping):
                raise SchemaReferenceError("Unsupported schema reference scope")
            if token not in mapping:
                raise SchemaReferenceError("Schema reference target does not exist")
            current = mapping[token]
        elif isinstance(current, (list, tuple)):
            items = cast(Sequence[object], current)
            if (
                not token.isascii()
                or not token.isdecimal()
                or (len(token) > 1 and token.startswith("0"))
                or len(token) > len(str(len(items)))
            ):
                raise SchemaReferenceError("Invalid schema reference array index")
            index = int(token)
            if index >= len(items):
                raise SchemaReferenceError("Schema reference target does not exist")
            current = items[index]
        else:
            raise SchemaReferenceError("Schema reference target does not exist")
    return current


def resolve_reference_target(
    root: object, *, reference: str, reject_schema_scopes: bool = False
) -> object:
    """Resolve one local JSON pointer without following a target reference."""
    return _pointer_target(
        root,
        reference,
        reject_schema_scopes=reject_schema_scopes,
    )


def resolve_reference_object(
    root: object, *, value: object, reject_schema_scopes: bool = False
) -> dict[str, object]:
    """Resolve a chain of local reference objects to a JSON object.

    Only the requested reference chain is followed; nested references remain
    untouched. External references, cyclic chains, and reference objects with
    sibling fields are rejected rather than silently discarded. When
    ``reject_schema_scopes`` is set, pointers traversing an ``$id`` or
    ``$schema`` boundary are also rejected.
    """
    seen: set[str] = set()
    current = value
    while True:
        try:
            resolved = msgspec.convert(current, type=dict[str, object], strict=True)
        except msgspec.ValidationError as exc:
            raise SchemaReferenceError(
                "Schema reference target must be an object"
            ) from exc
        if "$ref" not in resolved:
            return resolved
        reference = resolved["$ref"]
        if not isinstance(reference, str) or len(resolved) != 1:
            raise SchemaReferenceError("Invalid or ambiguous reference object")
        if reference in seen:
            raise SchemaReferenceError("Cyclic schema reference chain")
        seen.add(reference)
        current = resolve_reference_target(
            root,
            reference=reference,
            reject_schema_scopes=reject_schema_scopes,
        )
