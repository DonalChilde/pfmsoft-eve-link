"""Generate request factories pinned to a schema compatibility date."""

import keyword
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType
from typing import cast

from jinja2 import Environment, PackageLoader

from pfmsoft.eve_link.codegen._docstrings import render_docstring
from pfmsoft.eve_link.codegen.input import GenerationInput
from pfmsoft.eve_link.codegen.models import class_part, tag_module_name
from pfmsoft.eve_link.codegen.schema import (
    analyze_response_schemas,
    safe_dereference_schema,
)
from pfmsoft.eve_link.codegen.validators import (
    operation_function_name,
    validator_docstring,
)
from pfmsoft.eve_link.request_decoding import is_runtime_managed_header
from pfmsoft.eve_link.schema.models import EsiSchema
from pfmsoft.eve_link.schema.operation_index import (
    OperationIndex,
    ParameterMetadata,
    build_operation_index,
)
from pfmsoft.eve_link.schema.references import resolve_reference_object


class RequestFactoryGenerationError(ValueError):
    """A request factory cannot safely represent the schema."""


@dataclass(frozen=True, slots=True, kw_only=True)
class GeneratedRequestFactories:
    """Request-factory files keyed by paths relative to a generated package."""

    files: Mapping[str, str]

    def __post_init__(self) -> None:
        """Detach the source mapping from the caller."""
        object.__setattr__(self, "files", MappingProxyType(dict(self.files)))


def _argument_name(name: str) -> str:
    result = re.sub(r"[^a-zA-Z0-9_]+", "_", name).strip("_").lower()
    if not result or result[0].isdigit():
        result = f"parameter_{result}"
    if keyword.iskeyword(result):
        result += "_"
    return result


def _parameter_type(
    schema: Mapping[str, object], *, alias: str, aliases: dict[str, str]
) -> str:
    nullable = schema.get("nullable", False)
    type_name = schema.get("type")
    if nullable is not False or (
        isinstance(type_name, (list, tuple)) and "null" in type_name
    ):
        raise RequestFactoryGenerationError("nullable parameters are unsupported")
    if not isinstance(type_name, str):
        raise RequestFactoryGenerationError("parameter type is missing or unsupported")
    supported_formats: dict[str, set[str | None]] = {
        "integer": {None, "int32", "int64"},
        "number": {None, "float", "double"},
        "string": {None, "date", "date-time", "uuid"},
        "boolean": {None},
        "array": {None},
    }
    format_value = schema.get("format")
    if (
        type_name not in supported_formats
        or (format_value is not None and not isinstance(format_value, str))
        or format_value not in supported_formats[type_name]
    ):
        raise RequestFactoryGenerationError("parameter type or format is unsupported")
    enum = schema.get("enum")
    if enum is not None:
        if not isinstance(enum, (list, tuple)) or not enum:
            raise RequestFactoryGenerationError("parameter enum is invalid")
        enum_values = cast(Sequence[object], enum)
        allowed: dict[str, type[object]] = {
            "string": str,
            "integer": int,
            "boolean": bool,
        }
        expected = allowed.get(type_name)
        if expected is None or any(
            type(value) is not expected for value in enum_values
        ):
            raise RequestFactoryGenerationError("parameter enum values are unsupported")
        expression = f"Literal[{', '.join(repr(value) for value in enum_values)}]"
        previous = aliases.setdefault(alias, expression)
        if previous != expression:
            raise RequestFactoryGenerationError(f"parameter alias collision: {alias}")
        return alias
    if type_name == "array":
        items = schema.get("items")
        if not isinstance(items, Mapping):
            raise RequestFactoryGenerationError("array parameter requires item schema")
        item_schema = cast(Mapping[str, object], items)
        return f"list[{_parameter_type(item_schema, alias=f'{alias}Item', aliases=aliases)}]"
    return {"integer": "int", "number": "float", "string": "str", "boolean": "bool"}[
        type_name
    ]


def _parameter(
    *,
    parameter: ParameterMetadata,
    operation_id: str,
    index: OperationIndex,
    aliases: dict[str, str],
) -> tuple[str, str, str, bool, bool]:
    try:
        resolved = safe_dereference_schema(
            root=index.schema_document, schema=parameter.schema
        ).schema
        shared_language = (
            parameter.location == "header"
            and parameter.name.casefold() == "accept-language"
            and resolved.get("enum") is not None
        )
        hint = _parameter_type(
            resolved,
            alias=f"{class_part(operation_id)}{class_part(parameter.name)}",
            aliases={} if shared_language else aliases,
        )
        if shared_language:
            hint = "AcceptLanguage"
    except ValueError as error:
        raise RequestFactoryGenerationError(
            f"{operation_id} {parameter.location} parameter {parameter.name!r}: {error}"
        ) from error
    has_header_default = (
        parameter.location == "header"
        and parameter.name.casefold() in {"accept-language", "x-tenant"}
        and "default" in resolved
    )
    return (
        _argument_name(parameter.name),
        parameter.name,
        hint,
        parameter.required and not has_header_default,
        shared_language,
    )


def _parameter_descriptions(
    *,
    root: Mapping[str, object],
    path_item: Mapping[str, object],
    operation: Mapping[str, object],
) -> dict[tuple[str, str], str]:
    descriptions: dict[tuple[str, str], str] = {}
    for source in (path_item, operation):
        parameters = source.get("parameters", ())
        if not isinstance(parameters, (list, tuple)):
            continue
        for value in parameters:
            parameter = resolve_reference_object(root, value=value)
            name, location = parameter.get("name"), parameter.get("in")
            if not isinstance(name, str) or not isinstance(location, str):
                continue
            key = (location, name.casefold() if location == "header" else name)
            description = parameter.get("description")
            descriptions[key] = (
                description.strip() if isinstance(description, str) else ""
            )
    return descriptions


def _factory_docstring(
    *,
    operation_id: str,
    compatibility_date: str,
    raw_operation: Mapping[str, object],
    arguments: list[tuple[str, str]],
    response_doc: str | None,
) -> str:
    lines = [f"Build a request for {operation_id}."]
    details: list[str] = []
    for field in ("summary", "description"):
        value = raw_operation.get(field)
        if isinstance(value, str) and value.strip() and value.strip() not in details:
            details.append(value.strip())
    for detail in details:
        lines.extend(("", detail))
    lines.extend(("", "Args:"))
    for name, description in arguments:
        description_lines = description.splitlines()
        lines.append(f"    {name}: {description_lines[0]}")
        lines.extend(
            f"        {line}" if line else "" for line in description_lines[1:]
        )
    lines.extend(
        (
            "",
            "Returns:",
            f"    A request pinned to compatibility date `{compatibility_date}`.",
        )
    )
    if response_doc is not None:
        lines.extend(("", response_doc))
    return "\n".join(lines)


def generate_request_factories(
    *, schema: EsiSchema | GenerationInput
) -> GeneratedRequestFactories:
    """Generate request factories from one pinned schema."""
    document = (
        schema.raw_schema
        if schema.raw_schema is not None
        else schema.dereferenced_schema
    )
    index = build_operation_index(document)
    responses = analyze_response_schemas(schema=schema)
    candidates = {item.operation_id: item for item in responses.models}
    aliases: dict[str, dict[str, str]] = {}
    functions: dict[str, list[str]] = {}
    tags: dict[str, str] = {}
    authenticated_modules: set[str] = set()
    language_modules: set[str] = set()
    used_functions: set[str] = set()
    for operation in sorted(
        index.operations.values(), key=lambda item: item.operation_id
    ):
        raw_path = index.schema_document["paths"]
        if not isinstance(raw_path, Mapping):
            raise RequestFactoryGenerationError("Schema paths must be an object")
        path_item = resolve_reference_object(
            index.schema_document, value=raw_path[operation.path]
        )
        operation_value = path_item[operation.method.lower()]
        if not isinstance(operation_value, Mapping):
            raise RequestFactoryGenerationError(
                f"{operation.operation_id}: invalid operation"
            )
        raw_operation = cast(Mapping[str, object], operation_value)
        descriptions = _parameter_descriptions(
            root=index.schema_document,
            path_item=path_item,
            operation=raw_operation,
        )
        raw_tags = raw_operation.get("tags", ())
        if not isinstance(raw_tags, (tuple, list)):
            raise RequestFactoryGenerationError(
                f"{operation.operation_id}: invalid tags"
            )
        tags_list = cast(Sequence[object], raw_tags)
        if any(not isinstance(tag, str) for tag in tags_list):
            raise RequestFactoryGenerationError(
                f"{operation.operation_id}: invalid tags"
            )
        tag = next((tag for tag in tags_list if isinstance(tag, str)), "General")
        module = tag_module_name(tag)
        if not module.isidentifier():
            raise RequestFactoryGenerationError(f"Invalid tag module name: {tag!r}")
        if module in tags and tags[module] != tag:
            raise RequestFactoryGenerationError(f"Tag module collision: {tag!r}")
        tags[module] = tag
        module_aliases = aliases.setdefault(module, {})
        function_name = operation_function_name(operation.operation_id).removeprefix(
            "validate_"
        )
        if function_name in used_functions:
            raise RequestFactoryGenerationError(
                f"Factory name collision: {function_name}"
            )
        used_functions.add(function_name)
        arguments: list[str] = []
        argument_docs: list[tuple[str, str]] = []
        assignments: dict[str, list[str]] = {"path": [], "query": [], "header": []}
        optional_assignments: dict[str, list[str]] = {
            "path": [],
            "query": [],
            "header": [],
        }
        used_names = {
            "user_data",
            "request_body",
            "auth_character_id",
            "credential_name",
        }
        for parameter in operation.parameters:
            if parameter.location == "header" and is_runtime_managed_header(
                parameter.name
            ):
                continue
            if parameter.location == "query" and parameter.name == "page":
                if operation.pagination != "x-pages":
                    raise RequestFactoryGenerationError(
                        f"{operation.operation_id} query page requires X-Pages pagination"
                    )
                continue
            name, wire_name, hint, required, shared_language = _parameter(
                parameter=parameter,
                operation_id=operation.operation_id,
                index=index,
                aliases=module_aliases,
            )
            if shared_language:
                language_modules.add(module)
            if name in used_names:
                raise RequestFactoryGenerationError(
                    f"{operation.operation_id}: parameter name collision for {name!r}"
                )
            used_names.add(name)
            arguments.append(
                f"{name}: {hint}" if required else f"{name}: {hint} | None = None"
            )
            description_key = (
                parameter.location,
                wire_name.casefold() if parameter.location == "header" else wire_name,
            )
            description = descriptions.get(description_key) or (
                f"{parameter.location.capitalize()} parameter `{wire_name}`."
            )
            argument_docs.append((name, description))
            value = f"{wire_name!r}: {name}"
            target = assignments if required else optional_assignments
            target[parameter.location].append(value)
        security = raw_operation.get(
            "security", index.schema_document.get("security", ())
        )
        if not isinstance(security, (list, tuple)):
            raise RequestFactoryGenerationError(
                f"{operation.operation_id}: invalid security"
            )
        security_items = cast(Sequence[object], security)
        if any(not isinstance(item, Mapping) for item in security_items):
            raise RequestFactoryGenerationError(
                f"{operation.operation_id}: invalid security"
            )
        if any(not item for item in security_items) and any(security_items):
            raise RequestFactoryGenerationError(
                f"{operation.operation_id}: optional security is unsupported"
            )
        authenticated = bool(security_items) and any(security_items)
        if authenticated:
            authenticated_modules.add(module)
            arguments.extend(("auth_character_id: int", "credential_name: str"))
            argument_docs.extend(
                (
                    ("auth_character_id", "Character ID used for authorization."),
                    (
                        "credential_name",
                        "Name of the credential used for authorization.",
                    ),
                )
            )
        has_body = "requestBody" in raw_operation
        if has_body:
            arguments.append(
                "request_body: object"
                if operation.request_body_required
                else "request_body: object = msgspec.UNSET"
            )
            body = resolve_reference_object(
                index.schema_document, value=raw_operation["requestBody"]
            )
            body_description = body.get("description")
            argument_docs.append(
                (
                    "request_body",
                    body_description.strip()
                    if isinstance(body_description, str) and body_description.strip()
                    else "JSON request body.",
                )
            )
        arguments.append("user_data: str | msgspec.UnsetType = msgspec.UNSET")
        argument_docs.append(
            ("user_data", "Optional caller-provided correlation value.")
        )
        candidate = candidates.get(operation.operation_id)
        docstring = _factory_docstring(
            operation_id=operation.operation_id,
            compatibility_date=index.compatibility_date,
            raw_operation=raw_operation,
            arguments=argument_docs,
            response_doc=(
                validator_docstring(candidate).split("\n", 1)[1].strip()
                if candidate is not None
                else None
            ),
        )
        lines = [
            f"def {function_name}(*, {', '.join(arguments)}) -> EsiRequest:",
            render_docstring(docstring, indent="    "),
            "    return EsiRequest(",
            f"        operation_id={operation.operation_id!r},",
            f"        compatibility_date={index.compatibility_date!r},",
            "        user_data=user_data,",
        ]
        for location in ("path", "query", "header"):
            entries = list(assignments[location])
            if optional_assignments[location]:
                optional_values = ", ".join(optional_assignments[location])
                filtered = (
                    f"{{key: value for key, value in {{{optional_values}}}.items() "
                    "if value is not None}"
                )
                if entries:
                    entries.append(f"**{filtered}")
                    expression = "{" + ", ".join(entries) + "}"
                else:
                    expression = filtered
            else:
                expression = "{" + ", ".join(entries) + "}"
            lines.append(f"        {location}_parameters={expression},")
        if authenticated:
            lines.append(
                "        authorization=EsiAuthorization("
                "character_id=auth_character_id, credential_name=credential_name),"
            )
        if has_body:
            lines.append("        request_body=request_body,")
        lines.append("    )")
        functions.setdefault(module, []).append("\n".join(lines))
    for module in language_modules:
        if "AcceptLanguage" in aliases[module]:
            raise RequestFactoryGenerationError(
                f"Shared language type conflicts with an alias in {module}"
            )
    environment = Environment(
        loader=PackageLoader("pfmsoft.eve_link.templates", "codegen"),
        autoescape=False,
        keep_trailing_newline=True,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    template = environment.get_template("request_factory_tag.py.j2")
    files = {
        f"request_factory/{module}.py": template.render(
            docstring=render_docstring(
                f"Generated request factories for {tags[module]}."
            ),
            aliases=sorted(aliases[module].items()),
            authenticated=module in authenticated_modules,
            shared_language=module in language_modules,
            functions=functions[module],
        )
        for module in sorted(functions)
    }
    init_template = environment.get_template("models_package_init.py.j2")
    files["request_factory/__init__.py"] = init_template.render(
        docstring=render_docstring("Generated schema-pinned request factories."),
        modules=sorted(functions),
    )
    return GeneratedRequestFactories(files=files)
