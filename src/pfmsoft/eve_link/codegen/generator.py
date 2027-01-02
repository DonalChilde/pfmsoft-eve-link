"""Coordinate generation of a complete schema-pinned access package."""

import keyword
from collections.abc import Mapping
from dataclasses import dataclass
from importlib.metadata import version
from types import MappingProxyType

from whenever import Instant

from pfmsoft.eve_link.codegen._docstrings import render_docstring
from pfmsoft.eve_link.codegen.input import GenerationInput
from pfmsoft.eve_link.codegen.models import (
    generate_response_models,
    skipped_schema_report,
)
from pfmsoft.eve_link.codegen.request_factory import generate_request_factories
from pfmsoft.eve_link.codegen.schema import (
    analyze_response_schemas,
    safe_dereference_schema,
)
from pfmsoft.eve_link.codegen.validators import generate_response_validators
from pfmsoft.eve_link.schema.models import EsiSchema
from pfmsoft.eve_link.schema.operation_index import build_operation_index


class GenerationError(ValueError):
    """The schema cannot produce a complete generated package."""


@dataclass(frozen=True, slots=True, kw_only=True)
class GeneratedPackage:
    """A complete generated Python package held in memory."""

    package_name: str
    files: Mapping[str, str]

    def __post_init__(self) -> None:
        """Detach generated sources from the caller."""
        object.__setattr__(self, "files", MappingProxyType(dict(self.files)))


def _release_headers(
    schema: EsiSchema | GenerationInput,
) -> tuple[tuple[str, ...], str, str]:
    document = (
        schema.raw_schema
        if schema.raw_schema is not None
        else schema.dereferenced_schema
    )
    index = build_operation_index(document)
    languages: tuple[str, ...] | None = None
    default_language: str | None = None
    default_tenant: str | None = None
    for operation in index.operations.values():
        for parameter in operation.parameters:
            if parameter.location != "header":
                continue
            name = parameter.name.casefold()
            if name not in {"accept-language", "x-tenant"}:
                continue
            resolved = safe_dereference_schema(
                root=index.schema_document, schema=parameter.schema
            ).schema
            default = resolved.get("default")
            if not isinstance(default, str) or not default:
                raise GenerationError(
                    f"Missing or invalid default for {parameter.name}"
                )
            if name == "accept-language":
                enum = resolved.get("enum")
                if (
                    not isinstance(enum, (list, tuple))
                    or not enum
                    or any(not isinstance(item, str) or not item for item in enum)
                    or default not in enum
                ):
                    raise GenerationError("Missing or invalid AVAILABLE_LANGUAGES")
                choices = tuple(item for item in enum if isinstance(item, str))
                if languages is not None and (
                    languages != choices or default_language != default
                ):
                    raise GenerationError("Conflicting Accept-Language metadata")
                languages, default_language = choices, default
            else:
                if default_tenant is not None and default_tenant != default:
                    raise GenerationError("Conflicting X-Tenant metadata")
                default_tenant = default
    if languages is None or default_language is None:
        raise GenerationError("Missing AVAILABLE_LANGUAGES or DEFAULT_LANGUAGE")
    if default_tenant is None:
        raise GenerationError("Missing DEFAULT_TENANT")
    return languages, default_language, default_tenant


def generate_package(
    *, schema: EsiSchema | GenerationInput, package_name: str | None = None
) -> GeneratedPackage:
    """Generate request factories, response models, and validators in memory."""
    context = analyze_response_schemas(schema=schema)
    name = (
        package_name
        if package_name is not None
        else (f"esi_schema_{context.compatibility_date.replace('-', '_')}")
    )
    if not name.isidentifier() or keyword.iskeyword(name):
        raise GenerationError("Invalid Python package name")
    if schema.timestamp is None:
        raise GenerationError("Missing SCHEMA_RECEIVED_AT")
    try:
        received_at = Instant.parse_iso(schema.timestamp).format_iso()
    except ValueError as error:
        raise GenerationError("Invalid SCHEMA_RECEIVED_AT") from error
    languages, default_language, default_tenant = _release_headers(schema)
    models = generate_response_models(context=context)
    validators = generate_response_validators(context=context, models=models)
    factories = generate_request_factories(schema=schema)
    notes = (
        f"Generated access code for compatibility {context.compatibility_date}.\n\n"
        f"{skipped_schema_report(context.diagnostics)}"
    )
    init = (
        f"{render_docstring(notes)}\n\n"
        "from typing import Literal\n\n"
        f"type AcceptLanguage = Literal[{', '.join(repr(value) for value in languages)}]\n\n"
        f"COMPATIBILITY_DATE = {context.compatibility_date!r}\n"
        f"SCHEMA_RECEIVED_AT = {received_at!r}\n"
        f"AVAILABLE_LANGUAGES = {languages!r}\n"
        f"DEFAULT_LANGUAGE = {default_language!r}\n"
        f"DEFAULT_TENANT = {default_tenant!r}\n"
        f"GENERATOR_VERSION = {version('pfmsoft-eve-link')!r}\n"
    )
    files = {"__init__.py": init}
    for generated in (factories.files, models.files, validators.files):
        duplicates = files.keys() & generated.keys()
        if duplicates:
            raise GenerationError(
                f"Duplicate generated file paths: {sorted(duplicates)}"
            )
        files.update(generated)
    return GeneratedPackage(package_name=name, files=files)
