"""Render tag-grouped validators from immutable response-schema metadata."""

import keyword
import re
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from jinja2 import Environment, PackageLoader

from pfmsoft.eve_link.codegen._docstrings import render_docstring
from pfmsoft.eve_link.codegen.models import (
    GeneratedModels,
    natural_sort_key,
    tag_module_name,
)
from pfmsoft.eve_link.codegen.schema import (
    ResponseModelCandidate,
    ResponseSchemaContext,
)


class ValidatorGenerationError(ValueError):
    """Response validators cannot be represented by generated Python code."""


@dataclass(frozen=True, slots=True, kw_only=True)
class GeneratedValidators:
    """Validator package files keyed by paths relative to the generated package."""

    files: Mapping[str, str]

    def __post_init__(self) -> None:
        """Detach generated sources from caller-owned mappings."""
        object.__setattr__(self, "files", MappingProxyType(dict(self.files)))


def operation_function_name(operation_id: str) -> str:
    """Return the generated validator name for an operation."""
    parts: list[str] = []
    current: list[str] = []
    for character in operation_id:
        if character.isupper() and current:
            parts.append("".join(current))
            current = [character.lower()]
        else:
            current.append(character.lower())
    if current:
        parts.append("".join(current))
    name = re.sub(r"[^a-z0-9_]+", "_", "_".join(parts)).strip("_")
    if not name or name[0].isdigit():
        name = f"operation_{name}"
    if keyword.iskeyword(name):
        name = f"operation_{name}"
    return f"validate_{name}"


def _plain_schema(value: object) -> object:
    if isinstance(value, Mapping):
        return {key: _plain_schema(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return [_plain_schema(item) for item in value]
    return value


def _schema_shape(schema: Mapping[str, object]) -> str:
    alternatives = schema.get("oneOf")
    if isinstance(alternatives, (tuple, list)):
        return "one of " + ", ".join(
            _schema_shape(item) for item in alternatives if isinstance(item, Mapping)
        )
    schema_type = schema.get("type")
    if isinstance(schema_type, (tuple, list)):
        choices = [item for item in schema_type if item != "null"]
        schema_type = choices[0] if choices else "null"
    if schema_type is None:
        schema_type = (
            "object"
            if ("properties" in schema or "additionalProperties" in schema)
            else "JSON"
        )
    shape = {
        "array": "array",
        "boolean": "boolean",
        "integer": "integer",
        "null": "null",
        "number": "number",
        "object": "object",
        "string": "string",
    }.get(str(schema_type), "JSON")
    if schema.get("nullable") is True:
        return f"{shape} or null"
    return shape


def validator_docstring(candidate: ResponseModelCandidate) -> str:
    """Describe the operation and its declared success shapes."""
    lines = [f"Validate successful responses for {candidate.operation_id}."]
    lines.append("")
    lines.append("Success response shapes:")
    for response in candidate.responses:
        if response.schema is None:
            shape = "no body"
        else:
            shape = f"JSON {_schema_shape(response.schema)}"
        description = (
            " ".join(response.description.split())
            if response.description is not None
            else ""
        )
        suffix = f" - {description}" if description else ""
        lines.append(f"- {response.status_code}: {shape}{suffix}")
    return "\n".join(lines)


def _status_decoder(
    *,
    status_code: int,
    schema: Mapping[str, object] | None,
    model_type: str | None,
    one_of_types: Mapping[tuple[str, int, tuple[str, ...], int], str],
    one_of_tags: Mapping[tuple[str, int, tuple[str, ...], int], tuple[str, str]],
    operation_id: str,
    model_status_code: int | None,
    model_module: str,
) -> tuple[str, str, str | None, str | None]:
    schema_literal = "None" if schema is None else repr(_plain_schema(schema))
    if schema is None:
        return schema_literal, "None", None, None
    if model_type is None:
        raise ValidatorGenerationError(
            f"{operation_id} response {status_code} has no generated model type"
        )
    decoder = (
        "lambda value: msgspec.convert("
        f"value, type={model_module}.{model_type}, strict=True"
        ")"
    )
    if model_status_code is None:
        raise ValidatorGenerationError(
            f"{operation_id} response {status_code} has no model status"
        )
    branch_groups: dict[tuple[str, ...], dict[int, str]] = {}
    for (
        candidate_id,
        candidate_status,
        path,
        index,
    ), branch_type in one_of_types.items():
        if candidate_id == operation_id and candidate_status == model_status_code:
            branch_groups.setdefault(path, {})[index] = branch_type
    if not branch_groups:
        return schema_literal, decoder, None, None

    nested = []
    tagged = []
    for path, branches in sorted(branch_groups.items()):
        callbacks = ", ".join(
            f"{index}: lambda value: msgspec.convert("
            f"value, type={model_module}.{branch_type}, strict=True"
            ")"
            for index, branch_type in sorted(branches.items())
        )
        nested.append(f"{path!r}: {{{callbacks}}}")
        tag_values = {
            index: one_of_tags[(operation_id, model_status_code, path, index)]
            for index in branches
            if (operation_id, model_status_code, path, index) in one_of_tags
        }
        if tag_values:
            tagged_callbacks = ", ".join(
                f"{index}: {tag!r}" for index, tag in sorted(tag_values.items())
            )
            tagged.append(f"{path!r}: {{{tagged_callbacks}}}")
    return (
        schema_literal,
        decoder,
        "{" + ", ".join(nested) + "}",
        "{" + ", ".join(tagged) + "}" if tagged else None,
    )


def _render_validator(
    candidate: ResponseModelCandidate,
    *,
    models: GeneratedModels,
    model_module: str,
    compatibility_date: str,
) -> str:
    function_name = operation_function_name(candidate.operation_id)
    return_type = f"{model_module}.{candidate.name}"
    status_schemas: list[str] = []
    status_decoders: list[str] = []
    status_one_of_decoders: list[str] = []
    status_one_of_tags: list[str] = []
    for response in candidate.responses:
        model_type = models.status_types.get(
            (candidate.operation_id, response.status_code)
        )
        model_status = response.status_code
        if response.schema is not None:
            representative = next(
                (
                    item
                    for item in candidate.responses
                    if item.schema == response.schema
                ),
                None,
            )
            if representative is None:
                raise ValidatorGenerationError(
                    f"{candidate.operation_id} response {response.status_code} "
                    "has no matching model schema"
                )
            model_status = representative.status_code
        schema_literal, decoder, branch_decoders, branch_tags = _status_decoder(
            status_code=response.status_code,
            schema=response.schema,
            model_type=model_type,
            one_of_types=models.one_of_types,
            one_of_tags=models.one_of_tags,
            operation_id=candidate.operation_id,
            model_status_code=model_status if response.schema is not None else None,
            model_module=model_module,
        )
        status_schemas.append(f"{response.status_code}: {schema_literal}")
        if response.schema is None:
            status_decoders.append(f"{response.status_code}: None")
            continue
        status_decoders.append(f"{response.status_code}: {decoder}")
        if branch_decoders is not None:
            status_one_of_decoders.append(f"{response.status_code}: {branch_decoders}")
        if branch_tags is not None:
            status_one_of_tags.append(f"{response.status_code}: {branch_tags}")

    return (
        f"def {function_name}(success: EsiSuccess) -> "
        f"ValidatedSuccess[{return_type}] | ValidationFailure:\n"
        f"{render_docstring(validator_docstring(candidate), indent='    ')}\n"
        f"    result: ValidatedSuccess[{return_type}] | ValidationFailure = "
        "_validate_generated_response(\n"
        "        success=success,\n"
        f"        operation_id={candidate.operation_id!r},\n"
        f"        compatibility_date={compatibility_date!r},\n"
        "        response_schemas={" + ", ".join(status_schemas) + "},\n"
        "        decoders={" + ", ".join(status_decoders) + "},\n"
        "        one_of_decoders={" + ", ".join(status_one_of_decoders) + "},\n"
        "        one_of_tags={" + ", ".join(status_one_of_tags) + "},\n"
        "    )\n"
        "    return result"
    )


def generate_response_validators(
    *,
    context: ResponseSchemaContext,
    models: GeneratedModels,
) -> GeneratedValidators:
    """Generate validator modules for every supported response model."""
    errors = [item for item in context.diagnostics if item.kind == "error"]
    if errors:
        details = "; ".join(
            f"{item.operation_id or 'schema'}: {item.message}" for item in errors
        )
        raise ValidatorGenerationError(details)

    by_tag: dict[str, list[ResponseModelCandidate]] = {}
    module_tags: dict[str, str] = {}
    function_names: dict[str, str] = {}
    for candidate in context.models:
        module_name = tag_module_name(candidate.tag)
        previous_tag = module_tags.get(module_name)
        if previous_tag is not None and previous_tag != candidate.tag:
            raise ValidatorGenerationError(
                f"Tag module collision between {previous_tag!r} and {candidate.tag!r}"
            )
        module_tags[module_name] = candidate.tag
        function_name = operation_function_name(candidate.operation_id)
        previous_operation = function_names.get(function_name)
        if (
            previous_operation is not None
            and previous_operation != candidate.operation_id
        ):
            raise ValidatorGenerationError(
                f"Validator name collision between {previous_operation!r} "
                f"and {candidate.operation_id!r}"
            )
        function_names[function_name] = candidate.operation_id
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
    files: dict[str, str] = {}
    for module_name, tag in modules:
        candidates = tuple(sorted(by_tag[tag], key=lambda item: item.name))
        template = environment.get_template("validation_tag.py.j2")
        model_module = f"_models_{module_name}"
        functions = [
            _render_validator(
                candidate,
                models=models,
                model_module=model_module,
                compatibility_date=context.compatibility_date,
            )
            for candidate in candidates
        ]
        exports = [
            operation_function_name(candidate.operation_id) for candidate in candidates
        ]
        files[f"validation/{module_name}.py"] = template.render(
            docstring=render_docstring(
                f"Generated response validators for the {tag} tag."
            ),
            module_name=module_name,
            model_module=model_module,
            uses_msgspec=any(
                response.schema is not None
                for candidate in candidates
                for response in candidate.responses
            ),
            functions=functions,
            exports=sorted(exports, key=natural_sort_key),
        )

    functions_by_module = {
        module: [
            (candidate.operation_id, operation_function_name(candidate.operation_id))
            for candidate in sorted(
                by_tag[tag],
                key=lambda item: natural_sort_key(
                    operation_function_name(item.operation_id)
                ),
            )
        ]
        for module, tag in modules
    }
    package_template = environment.get_template("validation_package_init.py.j2")
    files["validation/__init__.py"] = package_template.render(
        modules=modules,
        functions_by_module=functions_by_module,
        exports=sorted(
            (name for entries in functions_by_module.values() for _, name in entries),
            key=natural_sort_key,
        ),
    )
    return GeneratedValidators(files=files)
