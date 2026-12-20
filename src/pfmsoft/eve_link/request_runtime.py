"""Schema-to-transport request construction for the eve-link rewrite."""

import hashlib
from dataclasses import dataclass
from typing import cast
from urllib.parse import quote

import msgspec
from httpx2 import URL

from pfmsoft.eve_link.models import EsiRequest
from pfmsoft.eve_link.protocols import HttpRequest
from pfmsoft.eve_link.request_decoding import is_runtime_managed_header
from pfmsoft.eve_link.schema.operation_index import (
    OperationIndex,
    ParameterMetadata,
)


@dataclass(frozen=True, slots=True)
class RuntimeHttpRequest:
    """A normalized HTTP request and deterministic logical cache key."""

    http: HttpRequest
    cache_key: str

    @property
    def method(self) -> str:
        """Return the HTTP method."""
        return self.http.method

    @property
    def url(self) -> str:
        """Return the fully resolved URL."""
        return self.http.url

    @property
    def query(self) -> dict[str, object]:
        """Return effective query values."""
        return self.http.query


def target_uri(request: HttpRequest) -> str:
    """Return the exact URL including query values used by the HTTP transport."""
    return str(URL(request.url, params=request.query))


def _parameter_value(
    value: object,
    *,
    parameter: ParameterMetadata,
) -> str | list[str]:
    if parameter.location == "query" and isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, list):
        items = [
            str(item).lower() if isinstance(item, bool) else str(item) for item in value
        ]
        if (
            parameter.location == "query"
            and parameter.style == "form"
            and parameter.explode
        ):
            return items
        separator = {
            "form": ",",
            "spaceDelimited": " ",
            "pipeDelimited": "|",
            "simple": ",",
        }.get(parameter.style)
        if separator is None:
            raise ValueError(
                f"Array serialization is unsupported for parameter style "
                f"'{parameter.style}'"
            )
        return separator.join(items)
    return str(value).lower() if isinstance(value, bool) else str(value)


def build_runtime_http_request(
    request: EsiRequest,
    *,
    index: OperationIndex,
) -> RuntimeHttpRequest:
    """Build one transport request and cache key from a parameterized request."""
    operation = index.operations.get(request.operation_id)
    if operation is None:
        raise ValueError("Unknown operation identifier")

    path_parameters = cast(
        dict[str, object],
        {}
        if isinstance(request.path_parameters, msgspec.UnsetType)
        else request.path_parameters,
    )
    query_parameters = cast(
        dict[str, object],
        {}
        if isinstance(request.query_parameters, msgspec.UnsetType)
        else request.query_parameters,
    )
    header_parameters = cast(
        dict[str, object],
        {}
        if isinstance(request.header_parameters, msgspec.UnsetType)
        else request.header_parameters,
    )

    url = operation.path
    for name, value in path_parameters.items():
        url = url.replace("{" + name + "}", quote(str(value), safe=""))

    if "{" in url:
        raise ValueError("Missing path parameter")

    effective_query: dict[str, object] = {}
    for parameter in operation.parameters:
        if parameter.location != "query" or parameter.name == "page":
            continue
        if parameter.name in query_parameters:
            effective_query[parameter.name] = _parameter_value(
                query_parameters[parameter.name], parameter=parameter
            )
        elif "default" in parameter.schema:
            effective_query[parameter.name] = _parameter_value(
                parameter.schema["default"], parameter=parameter
            )

    effective_headers: dict[str, str] = {}
    for parameter in operation.parameters:
        if parameter.location != "header" or is_runtime_managed_header(parameter.name):
            continue
        supplied_name = next(
            (
                name
                for name in header_parameters
                if name.casefold() == parameter.name.casefold()
            ),
            None,
        )
        if supplied_name is not None:
            serialized = _parameter_value(
                header_parameters[supplied_name],
                parameter=parameter,
            )
            if not isinstance(serialized, str):
                raise ValueError("Header arrays must serialize to one value")
            effective_headers[parameter.name] = serialized
        elif "default" in parameter.schema:
            serialized = _parameter_value(
                parameter.schema["default"], parameter=parameter
            )
            if not isinstance(serialized, str):
                raise ValueError("Header arrays must serialize to one value")
            effective_headers[parameter.name] = serialized

    for name in header_parameters:
        if is_runtime_managed_header(name) or name.casefold() in {
            "accept-language",
            "x-tenant",
        }:
            continue
        effective_headers[name] = str(header_parameters[name])
    effective_headers["X-Compatibility-Date"] = index.compatibility_date

    body: object = None
    if not isinstance(request.request_body, msgspec.UnsetType):
        body = request.request_body

    resolved_url = f"https://esi.evetech.net/latest{url}"
    logical_key = msgspec.json.encode(
        [
            operation.method,
            url,
            sorted(effective_query.items()),
            sorted(
                (name.casefold(), value) for name, value in effective_headers.items()
            ),
        ]
    )
    cache_key = "eve-link:" + hashlib.sha256(logical_key).hexdigest()

    return RuntimeHttpRequest(
        http=HttpRequest(
            method=operation.method,
            url=resolved_url,
            query=effective_query,
            headers=effective_headers,
            body=body,
        ),
        cache_key=cache_key,
    )
