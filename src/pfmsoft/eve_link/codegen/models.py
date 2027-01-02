"""Render tag-grouped response models from immutable schema metadata."""

import keyword
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import cast
from urllib.parse import unquote

from jinja2 import Environment, PackageLoader

from pfmsoft.eve_link.codegen._docstrings import render_docstring
from pfmsoft.eve_link.codegen.schema import (
    ReferenceProvenance,
    ResponseModelCandidate,
    ResponseSchemaContext,
    SchemaDiagnostic,
    SuccessResponseSchema,
)

_SUPPORTED_ANNOTATIONS = frozenset(
    {
        "default",
        "deprecated",
        "description",
        "example",
        "examples",
        "externalDocs",
        "format",
        "readOnly",
        "title",
        "writeOnly",
        "xml",
    }
)


def natural_sort_key(value: str) -> tuple[tuple[int, int | str], ...]:
    """Sort generated names numerically within otherwise textual names."""
    return tuple(
        (0, int(part)) if part.isascii() and part.isdecimal() else (1, part)
        for part in re.split(r"([0-9]+)", value)
    )


_SUPPORTED_SCHEMA_KEYWORDS = _SUPPORTED_ANNOTATIONS | {
    "additionalProperties",
    "enum",
    "items",
    "nullable",
    "oneOf",
    "properties",
    "required",
    "type",
    "uniqueItems",
}
_OPAQUE_JSON_EXCEPTION_DATE = "2026-11-19"
_OPAQUE_JSON_EXCEPTION_OPERATION = "GetCorporationsProjectsDetail"
_OPAQUE_JSON_EXCEPTION_PATH = (
    "properties",
    "configuration",
    "oneOf",
    "16",
    "properties",
    "unknown",
    "properties",
    "data",
)
_FREELANCE_EXCEPTION_DATE = "2026-11-19"
_FREELANCE_EXCEPTION_OPERATION = "GetFreelanceJobsDetail"
_FREELANCE_EXCEPTION_PATH = (
    "properties",
    "configuration",
    "properties",
    "parameters",
)
_FREELANCE_COMPONENT_REFERENCE = "#/components/schemas/FreelanceJobsDetailConfiguration"
_FREELANCE_PARAMETER_VARIANTS = (
    "matcher",
    "options",
    "boolean",
    "corporation_item_delivery",
)
_ONE_OF_TAG_FIELD = "_eve_link_oneof_tag"


type OneOfTypeKey = tuple[str, int, tuple[str, ...], int]
type StatusTypeKey = tuple[str, int]
type OneOfTag = tuple[str, str]


class ModelGenerationError(ValueError):
    """Response schemas cannot be represented by supported generated models."""


@dataclass(frozen=True, slots=True, kw_only=True)
class GeneratedModels:
    """Model package files keyed by paths relative to the generated package."""

    files: Mapping[str, str]
    one_of_types: Mapping[OneOfTypeKey, str] = field(default_factory=dict)
    one_of_tags: Mapping[OneOfTypeKey, OneOfTag] = field(default_factory=dict)
    status_types: Mapping[StatusTypeKey, str | None] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Detach generated sources from caller-owned mappings."""
        object.__setattr__(self, "files", MappingProxyType(dict(self.files)))
        object.__setattr__(
            self,
            "one_of_types",
            MappingProxyType(dict(self.one_of_types)),
        )
        object.__setattr__(
            self,
            "one_of_tags",
            MappingProxyType(dict(self.one_of_tags)),
        )
        object.__setattr__(
            self,
            "status_types",
            MappingProxyType(dict(self.status_types)),
        )


def _as_object(value: object, *, label: str) -> Mapping[str, object]:
    if not isinstance(value, Mapping):
        raise ModelGenerationError(f"{label} must be an object")
    mapping = cast(Mapping[object, object], value)
    if not all(isinstance(key, str) for key in mapping):
        raise ModelGenerationError(f"{label} contains a non-string key")
    return cast(Mapping[str, object], mapping)


def class_part(value: str) -> str:
    """Convert a schema name into a Python class-name component."""
    parts = re.findall(r"[A-Za-z0-9]+", value)
    return "".join(part[:1].upper() + part[1:] for part in parts) or "Field"


def tag_module_name(tag: str) -> str:
    """Convert a schema tag into a Python module name."""
    name = re.sub(r"[^a-z0-9]+", "_", tag.strip().lower()).strip("_")
    name = name or "general"
    if keyword.iskeyword(name):
        name = f"tag_{name}"
    return name


def _field_attribute(name: str, *, used: set[str]) -> str:
    candidate = name if name.isidentifier() and not keyword.iskeyword(name) else ""
    if not candidate:
        candidate = re.sub(r"[^A-Za-z0-9_]+", "_", name).strip("_").lower()
        if not candidate or candidate[0].isdigit():
            candidate = f"field_{candidate}"
    base = candidate
    suffix = 2
    while candidate in used or keyword.iskeyword(candidate):
        candidate = f"{base}_{suffix}"
        suffix += 1
    used.add(candidate)
    return candidate


def _literal_value(value: object) -> str:
    if value is None or isinstance(value, (bool, int, str)):
        return repr(value)
    raise ModelGenerationError(
        "Enum values must be strings, integers, booleans, or null"
    )


@dataclass(slots=True)
class _TagRenderer:
    """Build definitions for one generated tag module."""

    tag: str
    compatibility_date: str
    definitions: list[str] = field(default_factory=list)
    uses_literal: bool = False
    uses_msgspec: bool = False
    registered: dict[str, tuple[str, object]] = field(default_factory=dict)
    one_of_types: dict[OneOfTypeKey, str] = field(default_factory=dict)
    one_of_tags: dict[OneOfTypeKey, OneOfTag] = field(default_factory=dict)
    status_types: dict[StatusTypeKey, str | None] = field(default_factory=dict)

    def _reserve(self, *, name: str, kind: str, shape: object) -> bool:
        if not name.isidentifier() or keyword.iskeyword(name):
            raise ModelGenerationError(f"Invalid generated model name {name!r}")
        previous = self.registered.get(name)
        if previous is None:
            self.registered[name] = (kind, shape)
            return True
        if previous == (kind, shape):
            return False
        raise ModelGenerationError(
            f"Model name collision for {name!r}; rename or disambiguate the "
            "source schema"
        )

    def _emit_alias(self, *, name: str, expression: str) -> str:
        if self._reserve(name=name, kind="alias", shape=expression):
            self.definitions.append(f"type {name} = {expression}")
        return name

    def _enum_type(self, *, name: str, values: object) -> str:
        if not isinstance(values, (list, tuple)) or not values:
            raise ModelGenerationError("Enum schemas must declare at least one value")
        alias = f"{name}Enum"
        self.uses_literal = True
        expression = f"Literal[{', '.join(_literal_value(item) for item in values)}]"
        return self._emit_alias(name=alias, expression=expression)

    def _component_name(
        self,
        *,
        path: tuple[str, ...],
        provenance: tuple[ReferenceProvenance, ...],
    ) -> str | None:
        for item in provenance:
            if item.path != path:
                continue
            try:
                reference = unquote(
                    item.reference[1:], encoding="utf-8", errors="strict"
                )
            except UnicodeDecodeError as error:
                raise ModelGenerationError(
                    "Invalid component reference encoding"
                ) from error
            parts = reference.split("/")
            if (
                len(parts) >= 4
                and parts[1:3] == ["components", "schemas"]
                and len(parts) == 4
            ):
                component = parts[3].replace("~1", "/").replace("~0", "~")
                return class_part(component)
        return None

    def _validate_keywords(self, schema: Mapping[str, object]) -> None:
        unsupported = sorted(
            key
            for key in schema
            if key not in _SUPPORTED_SCHEMA_KEYWORDS and not key.startswith("x-")
        )
        if unsupported:
            raise ModelGenerationError(
                "Unsupported schema keyword(s): " + ", ".join(unsupported)
            )

    def _freelance_parameters_type(
        self,
        *,
        schema_value: object,
        path: tuple[str, ...],
        provenance: tuple[ReferenceProvenance, ...],
        operation_id: str,
    ) -> str | None:
        if (
            self.compatibility_date != _FREELANCE_EXCEPTION_DATE
            or operation_id != _FREELANCE_EXCEPTION_OPERATION
            or path != _FREELANCE_EXCEPTION_PATH
        ):
            return None
        if not any(
            item.path == ("properties", "configuration")
            and item.reference == _FREELANCE_COMPONENT_REFERENCE
            for item in provenance
        ):
            raise ModelGenerationError(
                "Freelance parameters exception is missing its approved "
                "component reference"
            )
        schema = _as_object(schema_value, label="Freelance parameters schema")
        additional = _as_object(
            schema.get("additionalProperties"),
            label="Freelance parameters additionalProperties",
        )
        alternatives = additional.get("oneOf")
        if (
            schema.get("type") != "object"
            or additional.get("type") not in (None, "object")
            or not isinstance(alternatives, (list, tuple))
            or len(alternatives) != len(_FREELANCE_PARAMETER_VARIANTS)
        ):
            raise ModelGenerationError(
                "Freelance parameters exception no longer matches its approved "
                "map and variant structure"
            )
        for expected_title, alternative_value in zip(
            _FREELANCE_PARAMETER_VARIANTS, alternatives, strict=True
        ):
            alternative = _as_object(
                alternative_value,
                label="Freelance parameters oneOf alternative",
            )
            properties = _as_object(
                alternative.get("properties"),
                label="Freelance parameters variant properties",
            )
            if (
                alternative.get("type") != "object"
                or alternative.get("title") != expected_title
                or tuple(properties) != (expected_title,)
            ):
                raise ModelGenerationError(
                    "Freelance parameters exception no longer matches its "
                    "approved map and variant structure"
                )
        return "dict[str, dict[str, object]]"

    def _type_expression(
        self,
        *,
        schema_value: object,
        name_hint: str,
        path: tuple[str, ...],
        provenance: tuple[ReferenceProvenance, ...],
        operation_id: str,
        status_code: int,
        one_of_tag: str | None = None,
    ) -> str:
        freelance_type = self._freelance_parameters_type(
            schema_value=schema_value,
            path=path,
            provenance=provenance,
            operation_id=operation_id,
        )
        if freelance_type is not None:
            return freelance_type
        if (
            self.compatibility_date == _OPAQUE_JSON_EXCEPTION_DATE
            and operation_id == _OPAQUE_JSON_EXCEPTION_OPERATION
            and path == _OPAQUE_JSON_EXCEPTION_PATH
        ):
            schema = _as_object(schema_value, label="Opaque JSON exception schema")
            if (
                set(schema) != {"description", "examples"}
                or not isinstance(schema.get("description"), str)
                or not isinstance(schema.get("examples"), (list, tuple))
            ):
                raise ModelGenerationError(
                    "Opaque JSON exception schema at "
                    f"{'/'.join(path)} no longer matches the approved "
                    "description/examples-only shape"
                )
            return "object"
        try:
            return self._type_expression_impl(
                schema_value=schema_value,
                name_hint=name_hint,
                path=path,
                provenance=provenance,
                operation_id=operation_id,
                status_code=status_code,
                one_of_tag=one_of_tag,
            )
        except ModelGenerationError as error:
            message = str(error)
            if "[schema path:" in message:
                raise
            schema_path = "/".join(path) or "<root>"
            raise ModelGenerationError(
                f"{message} [schema path: {schema_path}]"
            ) from error

    def _type_expression_impl(
        self,
        *,
        schema_value: object,
        name_hint: str,
        path: tuple[str, ...],
        provenance: tuple[ReferenceProvenance, ...],
        operation_id: str,
        status_code: int,
        one_of_tag: str | None,
    ) -> str:
        schema = _as_object(schema_value, label="Response schema")
        self._validate_keywords(schema)
        if "oneOf" in schema:
            unsupported_one_of = sorted(
                key
                for key in schema
                if key not in _SUPPORTED_ANNOTATIONS
                and key not in {"nullable", "oneOf", "type"}
                and not key.startswith("x-")
            )
            if unsupported_one_of:
                raise ModelGenerationError(
                    "oneOf combined with unsupported schema keyword(s): "
                    + ", ".join(unsupported_one_of)
                )

        nullable = schema.get("nullable", False)
        if not isinstance(nullable, bool):
            raise ModelGenerationError("Schema nullable must be a boolean")
        type_value = schema.get("type")
        if isinstance(type_value, (list, tuple)):
            choices = list(type_value)
            if not all(isinstance(item, str) for item in choices):
                raise ModelGenerationError("Schema type arrays must contain strings")
            nullable = nullable or "null" in choices
            choices = [item for item in choices if item != "null"]
            if len(choices) != 1:
                raise ModelGenerationError("Union schema types are not supported")
            type_value = choices[0]
        if type_value is not None and not isinstance(type_value, str):
            raise ModelGenerationError("Schema type must be a string")
        unique_items = schema.get("uniqueItems", False)
        if not isinstance(unique_items, bool):
            raise ModelGenerationError("Schema uniqueItems must be a boolean")
        if unique_items and type_value != "array":
            raise ModelGenerationError("uniqueItems is only supported on array schemas")

        if "enum" in schema:
            base_type = self._enum_type(name=name_hint, values=schema["enum"])
        elif "oneOf" in schema:
            alternatives = schema["oneOf"]
            if not isinstance(alternatives, (list, tuple)) or not alternatives:
                raise ModelGenerationError("oneOf must declare at least one schema")
            branch_types = []
            for index, alternative in enumerate(alternatives):
                branch_name = f"{name_hint}Option{index + 1}"
                branch_tag = f"{operation_id}:{status_code}:{'/'.join(path)}:{index}"
                branch_type = self._type_expression(
                    schema_value=alternative,
                    name_hint=branch_name,
                    path=(*path, "oneOf", str(index)),
                    provenance=provenance,
                    operation_id=operation_id,
                    status_code=status_code,
                    one_of_tag=branch_tag,
                )
                existing = self.registered.get(branch_name)
                if existing is None:
                    self._emit_alias(name=branch_name, expression=branch_type)
                elif existing[0] == "struct":
                    if branch_type != branch_name:
                        raise ModelGenerationError(
                            f"Model name collision for {branch_name!r}"
                        )
                elif existing != ("alias", branch_type):
                    raise ModelGenerationError(
                        f"Model name collision for {branch_name!r}"
                    )
                branch_types.append(branch_name)
                self.one_of_types[(operation_id, status_code, path, index)] = (
                    branch_name
                )
                if existing is not None and existing[0] == "struct":
                    self.one_of_tags[(operation_id, status_code, path, index)] = (
                        _ONE_OF_TAG_FIELD,
                        branch_tag,
                    )
            base_type = " | ".join(dict.fromkeys(branch_types))
        elif type_value == "array":
            if "items" not in schema:
                raise ModelGenerationError("Array schemas must declare items")
            item_type = self._type_expression(
                schema_value=schema["items"],
                name_hint=f"{name_hint}Item",
                path=(*path, "items"),
                provenance=provenance,
                operation_id=operation_id,
                status_code=status_code,
                one_of_tag=one_of_tag,
            )
            base_type = f"list[{item_type}]"
        elif (
            type_value == "object"
            or "properties" in schema
            or "additionalProperties" in schema
        ):
            base_type = self._object_type(
                schema=schema,
                name_hint=name_hint,
                path=path,
                provenance=provenance,
                operation_id=operation_id,
                status_code=status_code,
                one_of_tag=one_of_tag,
            )
        elif type_value == "string":
            base_type = "str"
        elif type_value == "integer":
            base_type = "int"
        elif type_value == "number":
            base_type = "float"
        elif type_value == "boolean":
            base_type = "bool"
        elif type_value == "null":
            base_type = "None"
        else:
            raise ModelGenerationError("Response schema has no supported type")
        if nullable and base_type != "None":
            base_type = f"{base_type} | None"
        return base_type

    def _object_type(
        self,
        *,
        schema: Mapping[str, object],
        name_hint: str,
        path: tuple[str, ...],
        provenance: tuple[ReferenceProvenance, ...],
        operation_id: str,
        status_code: int,
        one_of_tag: str | None,
    ) -> str:
        properties_value = schema.get("properties")
        additional = schema.get("additionalProperties")
        properties = (
            _as_object(properties_value, label="Response object properties")
            if properties_value is not None
            else None
        )
        if additional is True:
            raise ModelGenerationError(
                "Schema with additionalProperties: true must be skipped"
            )
        required_value = schema.get("required", ())
        if not isinstance(required_value, (list, tuple)) or not all(
            isinstance(name, str) for name in required_value
        ):
            raise ModelGenerationError(
                "Response object required fields must be strings"
            )
        required = set(required_value)
        if required - (properties or {}).keys():
            raise ModelGenerationError("Response object requires an undeclared field")
        if not properties and isinstance(additional, Mapping):
            value_type = self._type_expression(
                schema_value=additional,
                name_hint=f"{name_hint}Value",
                path=(*path, "additionalProperties"),
                provenance=provenance,
                operation_id=operation_id,
                status_code=status_code,
                one_of_tag=None,
            )
            return f"dict[str, {value_type}]"

        model_name = name_hint
        if path and one_of_tag is None:
            component_name = self._component_name(path=path, provenance=provenance)
            if component_name is not None:
                model_name = component_name
        if properties is None:
            properties = {}

        if one_of_tag is not None and _ONE_OF_TAG_FIELD in properties:
            raise ModelGenerationError(
                f"oneOf branch uses reserved tag field {_ONE_OF_TAG_FIELD!r}"
            )
        struct_shape: object = (
            (schema, one_of_tag) if one_of_tag is not None else schema
        )
        if not self._reserve(name=model_name, kind="struct", shape=struct_shape):
            return model_name
        self.uses_msgspec = True
        used_attributes: set[str] = set()
        fields: list[tuple[str, str]] = []
        sorted_properties = sorted(properties)
        for wire_name in sorted_properties:
            child = properties[wire_name]
            child_name = f"{model_name}{class_part(wire_name)}"
            child_path = (*path, "properties", wire_name)
            child_type = self._type_expression(
                schema_value=child,
                name_hint=child_name,
                path=child_path,
                provenance=provenance,
                operation_id=operation_id,
                status_code=status_code,
                one_of_tag=None,
            )
            is_required = wire_name in required
            if not is_required:
                child_type = f"{child_type} | msgspec.UnsetType"
            attribute = _field_attribute(wire_name, used=used_attributes)
            if attribute == wire_name:
                field_line = f"    {attribute}: {child_type}"
                if not is_required:
                    field_line += " = msgspec.UNSET"
            else:
                field_line = f"    {attribute}: {child_type} = msgspec.field("
                field_line += f"name={wire_name!r}"
                if not is_required:
                    field_line += ", default=msgspec.UNSET"
                field_line += ")"
            fields.append((wire_name, field_line))

        if isinstance(additional, Mapping):
            value_type = self._type_expression(
                schema_value=additional,
                name_hint=f"{model_name}AdditionalPropertyValue",
                path=(*path, "additionalProperties"),
                provenance=provenance,
                operation_id=operation_id,
                status_code=status_code,
                one_of_tag=None,
            )
            map_name = _field_attribute("additional_properties", used=used_attributes)
            fields.append(
                (
                    "additional_properties",
                    (
                        f"    {map_name}: dict[str, {value_type}] | "
                        "msgspec.UnsetType = msgspec.UNSET"
                    ),
                )
            )
        elif additional not in (None, False):
            raise ModelGenerationError(
                "additionalProperties must be a schema or boolean"
            )

        lines = [
            (
                f"class {model_name}(msgspec.Struct, frozen=True, "
                "forbid_unknown_fields=True, kw_only=True"
                + (
                    f", tag={one_of_tag!r}, tag_field={_ONE_OF_TAG_FIELD!r}"
                    if one_of_tag is not None
                    else ""
                )
                + "):"
            )
        ]
        description = schema.get("description")
        documentation = f"Response object for {operation_id}."
        if isinstance(description, str) and description.strip():
            documentation += f"\n\n{description.strip()}"
        lines.append(
            render_docstring(
                documentation,
                indent="    ",
            )
        )
        lines.extend(line for _, line in sorted(fields))
        self.definitions.append("\n".join(lines))
        return model_name

    def _response_expression(self, candidate: ResponseModelCandidate) -> str:
        body_responses: list[SuccessResponseSchema] = []
        has_bodyless = False
        for response in candidate.responses:
            if response.schema is None:
                has_bodyless = True
                continue
            if not any(
                previous.schema == response.schema for previous in body_responses
            ):
                body_responses.append(response)

        requires_union = has_bodyless or len(body_responses) > 1
        if not requires_union and body_responses:
            response = body_responses[0]
            try:
                expression = self._type_expression(
                    schema_value=response.schema,
                    name_hint=candidate.name,
                    path=(),
                    provenance=response.provenance,
                    operation_id=candidate.operation_id,
                    status_code=response.status_code,
                )
            except ModelGenerationError as error:
                raise ModelGenerationError(
                    f"{candidate.operation_id} response {response.status_code}: {error}"
                ) from error
            for item in candidate.responses:
                self.status_types[(candidate.operation_id, item.status_code)] = (
                    None if item.schema is None else candidate.name
                )
            return expression

        expressions: list[str] = []
        response_types: dict[int, str] = {}
        for response in body_responses:
            status_name = f"{candidate.name}Status{response.status_code}"
            try:
                expression = self._type_expression(
                    schema_value=response.schema,
                    name_hint=status_name,
                    path=(),
                    provenance=response.provenance,
                    operation_id=candidate.operation_id,
                    status_code=response.status_code,
                )
            except ModelGenerationError as error:
                raise ModelGenerationError(
                    f"{candidate.operation_id} response {response.status_code}: {error}"
                ) from error
            if status_name not in self.registered:
                expression = self._emit_alias(
                    name=status_name,
                    expression=expression,
                )
            expressions.append(expression)
            response_types[response.status_code] = status_name
        for item in candidate.responses:
            if item.schema is None:
                self.status_types[(candidate.operation_id, item.status_code)] = None
                continue
            matching = next(
                response
                for response in body_responses
                if response.schema == item.schema
            )
            self.status_types[(candidate.operation_id, item.status_code)] = (
                response_types[matching.status_code]
            )
        if has_bodyless:
            expressions.append("None")
        return " | ".join(dict.fromkeys(expressions)) or "None"

    def render(self, candidates: tuple[ResponseModelCandidate, ...]) -> str:
        exports: list[str] = []
        for candidate in candidates:
            expression = self._response_expression(candidate)
            existing = self.registered.get(candidate.name)
            if existing is None:
                expression = self._emit_alias(
                    name=candidate.name,
                    expression=expression,
                )
            elif (
                existing[0] == "struct"
                and candidate.responses[0].schema is not None
                and existing[1] == candidate.responses[0].schema
            ):
                expression = candidate.name
            elif existing != ("alias", expression):
                raise ModelGenerationError(
                    f"Model name collision for {candidate.name!r}; "
                    "rename or disambiguate the source schema"
                )
            exports.append(candidate.name)

        notes = [f"Generated response models for {self.tag}."]
        if self.compatibility_date == _OPAQUE_JSON_EXCEPTION_DATE and any(
            candidate.operation_id == _OPAQUE_JSON_EXCEPTION_OPERATION
            for candidate in candidates
        ):
            notes.append(
                "GetCorporationsProjectsDetail preserves the decoded JSON value "
                "of configuration.oneOf[16].unknown.data as object without "
                "validating its inner shape."
            )
        if self.compatibility_date == _FREELANCE_EXCEPTION_DATE and any(
            candidate.operation_id == _FREELANCE_EXCEPTION_OPERATION
            for candidate in candidates
        ):
            notes.append(
                "FreelanceJobsDetailConfiguration.parameters is represented as "
                "a string-keyed map of objects; object contents and oneOf variants "
                "are not validated."
            )
        environment = Environment(
            loader=PackageLoader("pfmsoft.eve_link.templates", "codegen"),
            autoescape=False,
            keep_trailing_newline=True,
            trim_blocks=True,
            lstrip_blocks=True,
        )
        template = environment.get_template("models_tag.py.j2")
        return template.render(
            docstring=render_docstring("\n\n".join(notes)),
            uses_literal=self.uses_literal,
            uses_msgspec=self.uses_msgspec,
            definitions=self.definitions,
            exports=sorted(set(exports) | set(self.registered), key=natural_sort_key),
        )


def skipped_schema_report(
    diagnostics: tuple[SchemaDiagnostic, ...],
) -> str:
    """Summarize skipped response schemas in deterministic order."""
    skipped = sorted(
        {
            (
                item.operation_id or "unknown operation",
                "/".join(item.schema_path) or "response schema",
                item.message,
            )
            for item in diagnostics
            if item.kind == "skip"
        }
    )
    if not skipped:
        return "No response schemas were skipped."
    lines = ["Skipped response schemas:"]
    lines.extend(
        f"- {operation_id}: {path} ({reason})" for operation_id, path, reason in skipped
    )
    return "\n".join(lines)


def _opaque_json_exception_report(
    *, compatibility_date: str, candidates: tuple[ResponseModelCandidate, ...]
) -> str | None:
    if compatibility_date != _OPAQUE_JSON_EXCEPTION_DATE or not any(
        candidate.operation_id == _OPAQUE_JSON_EXCEPTION_OPERATION
        for candidate in candidates
    ):
        return None
    return (
        "Opaque JSON exception: "
        "GetCorporationsProjectsDetail.configuration.oneOf[16].unknown.data "
        "is retained as object without validating its inner shape."
    )


def _freelance_exception_report(
    *, compatibility_date: str, candidates: tuple[ResponseModelCandidate, ...]
) -> str | None:
    if compatibility_date != _FREELANCE_EXCEPTION_DATE or not any(
        candidate.operation_id == _FREELANCE_EXCEPTION_OPERATION
        for candidate in candidates
    ):
        return None
    return (
        "FreelanceJobsDetailConfiguration.parameters is represented as a "
        "string-keyed map of objects; object contents and oneOf variants are "
        "not validated."
    )


def generate_response_models(*, context: ResponseSchemaContext) -> GeneratedModels:
    """Generate model modules for all supported operation responses."""
    errors = [item for item in context.diagnostics if item.kind == "error"]
    if errors:
        details = "; ".join(
            f"{item.operation_id or 'schema'}: {item.message}" for item in errors
        )
        raise ModelGenerationError(details)

    by_tag: dict[str, list[ResponseModelCandidate]] = {}
    module_tags: dict[str, str] = {}
    for candidate in context.models:
        module_name = tag_module_name(candidate.tag)
        previous_tag = module_tags.get(module_name)
        if previous_tag is not None and previous_tag != candidate.tag:
            raise ModelGenerationError(
                f"Tag module collision between {previous_tag!r} and {candidate.tag!r}"
            )
        module_tags[module_name] = candidate.tag
        by_tag.setdefault(candidate.tag, []).append(candidate)

    modules = sorted(
        ((tag_module_name(tag), tag) for tag in by_tag),
        key=lambda item: item[0],
    )
    environment = Environment(
        loader=PackageLoader("pfmsoft.eve_link.templates", "codegen"),
        autoescape=False,
        keep_trailing_newline=True,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    exception_report = _opaque_json_exception_report(
        compatibility_date=context.compatibility_date,
        candidates=context.models,
    )
    freelance_report = _freelance_exception_report(
        compatibility_date=context.compatibility_date,
        candidates=context.models,
    )
    package_notes = [
        f"Generated response models for compatibility {context.compatibility_date}.",
        skipped_schema_report(context.diagnostics),
    ]
    if exception_report is not None:
        package_notes.append(exception_report)
    if freelance_report is not None:
        package_notes.append(freelance_report)
    files: dict[str, str] = {}
    one_of_types: dict[OneOfTypeKey, str] = {}
    one_of_tags: dict[OneOfTypeKey, OneOfTag] = {}
    status_types: dict[StatusTypeKey, str | None] = {}
    for module_name, tag in modules:
        candidates = tuple(
            sorted(
                by_tag[tag],
                key=lambda item: item.name,
            )
        )
        renderer = _TagRenderer(
            tag=tag,
            compatibility_date=context.compatibility_date,
        )
        files[f"models/{module_name}.py"] = renderer.render(candidates)
        one_of_types.update(renderer.one_of_types)
        one_of_tags.update(renderer.one_of_tags)
        status_types.update(renderer.status_types)
    if one_of_tags:
        package_notes.append(
            "oneOf object alternatives use the synthetic msgspec tag field "
            f"{_ONE_OF_TAG_FIELD!r}. Generated validators inject the tag after "
            "matching the schema. Decode these models through the validators, "
            "not directly from raw response bodies. msgspec serialization may "
            "include the synthetic tag field."
        )
    package_template = environment.get_template("models_package_init.py.j2")
    files["models/__init__.py"] = package_template.render(
        docstring=render_docstring("\n\n".join(package_notes)),
        modules=[module for module, _ in modules],
    )
    return GeneratedModels(
        files=files,
        one_of_types=one_of_types,
        one_of_tags=one_of_tags,
        status_types=status_types,
    )
