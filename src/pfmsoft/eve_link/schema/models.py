"""Schema models used to access ESI OpenAPI operations and metadata.

The core contract is that an ``EsiSchema`` instance provides deterministic
operation lookup by operationId and helper metadata used by validation and docs.
"""

from copy import deepcopy
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any, Literal, Self, TypedDict, cast

from whenever import Instant

from pfmsoft.eve_link.helpers.resolve_json_ref import resolve_internal_refs


class HttpMethod(StrEnum):
    """Enumeration of HTTP methods used in the ESI OpenAPI schema."""

    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"
    PATCH = "PATCH"
    HEAD = "HEAD"
    OPTIONS = "OPTIONS"


@dataclass(slots=True, kw_only=True, frozen=True)
class SchemaOperation:
    """Represents an operation defined in the ESI OpenAPI schema.

    This class is used to store the details of an operation, including the path, method,
    operation ID, and the full operation schema. This allows for easy access to the
    details of each operation when generating documentation or validating requests.

    This is a flattened view of one OpenAPI operation from
    ``paths.<path>.<method>``.
    """

    path: str
    method: HttpMethod
    operation_schema: dict[str, Any]

    @property
    def operation_id(self) -> str:
        """Extract the operation ID from the operation object."""
        return self.operation_schema.get("operationId", "")

    @property
    def tags(self) -> list[str]:
        """Extract the tags from the operation object, if present."""
        return [tag for tag in self.operation_schema.get("tags", [])]

    @property
    def description(self) -> str:
        """Extract the description from the operation object, if present."""
        return self.operation_schema.get("description", "")

    @property
    def path_and_query_parameters(self) -> list[dict[str, Any]]:
        """Extract all parameters from the operation object, if present."""
        return [
            deepcopy(param)
            for param in self.operation_schema.get("parameters", [])
            if param.get("in") in {"path", "query"}
        ]

    @property
    def path_parameters(self) -> list[dict[str, Any]]:
        """Extract the path parameters from the operation object, if present."""
        return [
            deepcopy(param)
            for param in self.operation_schema.get("parameters", [])
            if param.get("in") == "path"
        ]

    @property
    def query_parameters(self) -> list[dict[str, Any]]:
        """Extract the query parameters from the operation object, if present."""
        return [
            deepcopy(param)
            for param in self.operation_schema.get("parameters", [])
            if param.get("in") == "query"
        ]

    @property
    def header_params(self) -> list[dict[str, Any]]:
        """Extract the header parameters from the operation object, if present."""
        return [
            deepcopy(param)
            for param in self.operation_schema.get("parameters", [])
            if param.get("in") == "header"
        ]

    @property
    def response_keys(self) -> list[str]:
        """Extract the response keys from the operation object, if present."""
        return list(self.operation_schema.get("responses", {}).keys())

    @property
    def responses_200(self) -> dict[str, Any]:
        """Extract the response schema from the operation object, if present."""
        success_responses = (
            self.operation_schema.get("responses", {})
            .get("200", {})
            .get("content", {})
            .get("application/json", {})
            .get("schema", {})
        )
        return deepcopy(success_responses)

    @property
    def request_body(self) -> dict[str, Any] | None:
        """Extract the request body from the operation object, if present."""
        return deepcopy(self.operation_schema.get("requestBody"))

    @property
    def is_authentication_required(self) -> bool:
        """Determine if the operation requires authentication based on the presence of security requirements."""
        return "security" in self.operation_schema and bool(
            self.operation_schema["security"]
        )

    @property
    def pagination_scheme(self) -> Literal["x-pages", "cursor", "from_id", "none"]:
        """Identify the documented pagination mechanism for the operation."""
        explicit = self.operation_schema.get("x-pagination")
        explicit_schemes: dict[str, Literal["x-pages", "cursor", "from_id", "none"]] = {
            "cursor": "cursor",
            "from-id": "from_id",
            "from_id": "from_id",
        }
        if explicit is not None and explicit not in explicit_schemes:
            raise ValueError(
                f"Operation {self.operation_id} has unsupported x-pagination "
                f"value {explicit!r}"
            )

        response = self.operation_schema.get("responses", {}).get("200", {})
        headers = response.get("headers", {})
        has_x_pages = any(str(name).casefold() == "x-pages" for name in headers)
        if explicit is not None and has_x_pages:
            raise ValueError(
                f"Operation {self.operation_id} has conflicting pagination metadata"
            )
        if explicit is not None:
            return explicit_schemes[cast(str, explicit)]
        if has_x_pages:
            return "x-pages"
        if any(param.get("name") == "from_id" for param in self.query_parameters):
            return "from_id"
        return "none"

    @property
    def is_paged(self) -> bool:
        """Determine whether the operation declares a supported pagination scheme."""
        return self.pagination_scheme != "none"

    @property
    def is_cached(self) -> bool:
        """Determine if the operation is cacheable."""
        return self.method in {"GET", "get"}

    @property
    def summary(self) -> str | None:
        """Extract the summary from the operation object, if present."""
        return self.operation_schema.get("summary")

    @property
    def compatibility_date(self) -> str:
        """Extract the x-compatibility-date from the operation object, if present."""
        value = self.operation_schema.get("x-compatibility-date")
        if value is None:
            raise ValueError(
                f"Operation {self.operation_id} is missing required x-compatibility-date field."
            )
        return value

    @property
    def rate_limit(self) -> dict[str, Any] | None:
        """Extract the x-rate-limit from the operation object, if present."""
        return deepcopy(self.operation_schema.get("x-rate-limit"))

    @property
    def x_values(self) -> list[dict[str, Any]]:
        """Extract the x-values from the operation object, if present."""
        x_list: list[dict[str, Any]] = []
        for key, value in self.operation_schema.items():
            if key.startswith("x-"):
                x_list.append({key: deepcopy(value)})
        return x_list


class EsiSchemaTD(TypedDict):
    """Serialized EsiSchema envelope."""

    raw_schema: dict[str, Any] | None
    dereferenced_schema: dict[str, Any]
    timestamp: str | None


@dataclass(slots=True, kw_only=True)
class EsiSchema:
    """Represents the schema payload used for operation-level lookups.

    Can have an optional timestamp associated with it, representing the timestamp when
    the schema was fetched in nanoseconds.

    The model builds operation and tag indexes during initialization.
    """

    dereferenced_schema: dict[str, Any]
    raw_schema: dict[str, Any] | None = None
    timestamp: str | None = None
    """The timestamp associated with the schema, representing the timestamp when the
        schema was fetched as an ISO 8601 string. This field is optional and can be None 
        if the timestamp is not available or not applicable."""
    _schema_operations: dict[str, SchemaOperation] = field(
        default_factory=dict[str, SchemaOperation], init=False, repr=False
    )
    _operations_id_by_tag: dict[str, list[str]] = field(
        default_factory=dict[str, list[str]], init=False, repr=False
    )

    @property
    def timestamp_instant(self) -> Instant | None:
        """Get the timestamp as an Instant object, if available."""
        if self.timestamp is not None:
            return Instant.parse_iso(self.timestamp)
        return None

    def __post_init__(self) -> None:
        """Ensure that the schema is valid."""
        if "openapi" not in self.dereferenced_schema:
            raise ValueError("Invalid schema: missing 'openapi' field")
        # fill the schema operations dictionary
        self._build_schema_operations()
        self._build_operation_id_by_tag()

    def serialize(self, indent: int | None = None) -> str:
        """Serialize as an EsiSchemaTD-compatible JSON string.

        Output keys:
        - dereferenced_schema
        - timestamp
        """
        import json

        return json.dumps(
            {
                "raw_schema": self.raw_schema,
                "dereferenced_schema": self.dereferenced_schema,
                "timestamp": self.timestamp,
            },
            indent=indent,
        )

    @classmethod
    def deserialize(cls, json_str: str) -> EsiSchema:
        """Deserialize an EsiSchema compatible JSON string into an EsiSchema instance."""
        import json

        value: object = json.loads(json_str)
        if not isinstance(value, dict):
            raise TypeError("Invalid EsiSchema JSON envelope")
        envelope = cast(dict[object, object], value)
        if not all(isinstance(key, str) for key in envelope):
            raise TypeError("Invalid EsiSchema JSON envelope")
        typed_envelope = cast(dict[str, object], envelope)
        dereferenced_schema = typed_envelope.get("dereferenced_schema")
        raw_schema = typed_envelope.get("raw_schema")
        timestamp = typed_envelope.get("timestamp")
        if not isinstance(dereferenced_schema, dict):
            raise TypeError("Invalid dereferenced schema")
        if raw_schema is not None and not isinstance(raw_schema, dict):
            raise TypeError("Invalid raw schema")
        if timestamp is not None and not isinstance(timestamp, str):
            raise ValueError("Invalid schema timestamp")
        dereferenced_schema = cast(dict[object, object], dereferenced_schema)
        if not all(isinstance(key, str) for key in dereferenced_schema):
            raise TypeError("Invalid dereferenced schema")
        raw_schema = (
            None if raw_schema is None else cast(dict[object, object], raw_schema)
        )
        if raw_schema is not None and not all(
            isinstance(key, str) for key in raw_schema
        ):
            raise TypeError("Invalid raw schema")
        return cls(
            raw_schema=(
                cast(dict[str, Any], raw_schema) if raw_schema is not None else None
            ),
            dereferenced_schema=cast(dict[str, Any], dereferenced_schema),
            timestamp=timestamp,
        )

    def _build_schema_operations(self) -> None:
        """Build the schema operations dictionary from the dereferenced schema."""
        paths = self.dereferenced_schema.get("paths", {})
        for path, methods in paths.items():
            for method, operation in methods.items():
                operation_id = operation.get("operationId")
                if operation_id:
                    self._schema_operations[operation_id] = SchemaOperation(
                        path=path,
                        method=HttpMethod(method.upper()),
                        operation_schema=deepcopy(operation),
                    )

    def _build_operation_id_by_tag(self) -> None:
        """Build the operation ID by tag mapping from the schema operations."""
        if not self._schema_operations:
            raise ValueError(
                "Schema operations must be built before building operation ID by tag mapping."
            )
        tag_mapping: dict[str, list[str]] = {}
        for operation in self._schema_operations.values():
            for tag in operation.tags:
                if tag not in tag_mapping:
                    tag_mapping[tag] = []
                tag_mapping[tag].append(operation.operation_id)
        # sort the tags alphabetically, and the operation IDs within each tag alphabetically as well
        self._operations_id_by_tag = {
            tag: sorted(operation_ids)
            for tag, operation_ids in sorted(tag_mapping.items())
        }

    @classmethod
    def from_raw_schema(
        cls, raw_schema: dict[str, Any], timestamp: str | None = None
    ) -> Self:
        """Factory method to create an EsiSchema instance from a raw OpenAPI schema.

        This method resolves internal ``$ref`` values before creating ``EsiSchema``.

        Args:
            raw_schema: The raw OpenAPI schema as a dictionary.
            timestamp: The timestamp associated with the schema, representing the timestamp when the
                schema was fetched as an ISO 8601 string. This field is optional and can be None if the
                timestamp is not available or not applicable.

        Returns:
            An instance of EsiSchema with the dereferenced schema.
        """
        dereferenced_schema = resolve_internal_refs(raw_schema, raw_schema)
        return cls(
            raw_schema=deepcopy(raw_schema),
            dereferenced_schema=dereferenced_schema,
            timestamp=timestamp,
        )

    @property
    def operations(self) -> dict[str, SchemaOperation]:
        """Get a dictionary of all operations in the schema, keyed by operation ID."""
        return self._schema_operations

    @property
    def operations_id_by_tag(self) -> dict[str, list[str]]:
        """Get a dictionary mapping tags to lists of operation IDs."""
        return self._operations_id_by_tag

    @property
    def compatibility_date(self) -> str:
        """Get compatibility date, currently sourced from ``info.version``."""
        return self.version

    @property
    def version(self) -> str:
        """Get the version of the ESI schema based on the compatibility date."""
        version = cast(str, self.dereferenced_schema["info"]["version"])
        return version

    @property
    def base_url(self) -> str:
        """Get the base URL for the ESI API from the servers section of the schema."""
        return self.dereferenced_schema["servers"][0]["url"]

    def operation_url(self, operation_id: str) -> str:
        """Get full URL template for an operation ID.

        Raises:
            ValueError: If operation_id is not present in the schema.
        """
        operation = self.operations.get(operation_id)
        if operation is None:
            raise ValueError(f"Operation ID '{operation_id}' not found in ESI schema.")
        return f"{self.base_url}{operation.path}"

    @property
    def content_languages(self) -> set[str]:
        """Get the content languages supported by the ESI API from the schema."""
        return set(
            self.dereferenced_schema.get("components", {})
            .get("headers", {})
            .get("ContentLanguage", {})
            .get("schema", {})
            .get("enum", [])
        )
