"""Resolve schema-generation input without dereferencing the source document."""

from dataclasses import dataclass
from typing import cast

from whenever import Instant


@dataclass(frozen=True, slots=True, kw_only=True)
class GenerationInput:
    """The original schema documents and their normalized receipt timestamp."""

    raw_schema: dict[str, object] | None
    dereferenced_schema: dict[str, object] | None
    timestamp: str

    @property
    def compatibility_date(self) -> str:
        """Return the version from the document used for generation."""
        document = (
            self.raw_schema if self.raw_schema is not None else self.dereferenced_schema
        )
        if document is None:
            raise ValueError("Missing schema document")
        info = document["info"]
        if not isinstance(info, dict):
            raise TypeError("Invalid schema version")
        info = cast(dict[object, object], info)
        version = info.get("version")
        if not isinstance(version, str):
            raise TypeError("Invalid schema version")
        return version


def _document(value: object) -> dict[str, object]:
    if not isinstance(value, dict):
        raise TypeError("Invalid schema document")
    document = cast(dict[object, object], value)
    if (
        not all(isinstance(key, str) for key in document)
        or not isinstance(document.get("openapi"), str)
        or not isinstance(document.get("info"), dict)
        or not isinstance(document.get("paths"), dict)
    ):
        raise ValueError("Invalid schema document")
    return cast(dict[str, object], document)


def _timestamp(value: object) -> Instant | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise TypeError("Invalid schema receipt timestamp")
    try:
        return Instant.parse_iso(value)
    except ValueError as error:
        raise ValueError("Invalid schema receipt timestamp") from error


def resolve_generation_input(
    value: object, *, received_at: str | None = None
) -> GenerationInput:
    """Resolve the accepted schema input shapes and compare receipt timestamps."""
    if not isinstance(value, dict):
        raise TypeError("Invalid schema input")
    envelope = cast(dict[object, object], value)
    raw: dict[str, object] | None = None
    dereferenced: dict[str, object] | None = None
    if "openapi" in envelope:
        raw = _document(envelope)
        embedded_time = None
    elif "schema" in envelope and set(envelope) <= {"schema", "timestamp"}:
        raw = _document(envelope["schema"])
        embedded_time = envelope.get("timestamp")
    elif "dereferenced_schema" in envelope and set(envelope) <= {
        "raw_schema",
        "dereferenced_schema",
        "timestamp",
    }:
        dereferenced = _document(envelope["dereferenced_schema"])
        if envelope.get("raw_schema") is not None:
            raw = _document(envelope["raw_schema"])
        embedded_time = envelope.get("timestamp")
    else:
        raise ValueError("Invalid schema input envelope")

    embedded = _timestamp(embedded_time)
    supplied = _timestamp(received_at)
    if embedded is not None and supplied is not None and embedded != supplied:
        raise ValueError("Conflicting schema receipt timestamps")
    resolved = embedded if embedded is not None else supplied
    if resolved is None:
        raise ValueError("Missing schema receipt timestamp")
    return GenerationInput(
        raw_schema=raw,
        dereferenced_schema=dereferenced,
        timestamp=resolved.format_iso(),
    )
