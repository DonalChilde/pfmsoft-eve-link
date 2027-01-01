"""Typed request and result models for eve-link.

Result construction must use sanitized request and error data. Parsing, schema
validation, and redaction are performed by the request workflow, not these models.
"""

from datetime import UTC, datetime, timedelta
from typing import Literal

import msgspec

# msgspec cannot analyze a recursive JSON union; the JSON boundary validates values.
type JsonValue = object
type CacheStatus = Literal["hit", "miss", "revalidated", "refreshed", "not-cacheable"]
type CacheCheckStatus = Literal["fresh", "expired", "not-cached", "not-cacheable"]


class EsiAuthorization(msgspec.Struct, kw_only=True, forbid_unknown_fields=True):
    """Select an eve-auth credential by name and an authorized character ID.

    Store identity here, not an access token. The runtime acquires the token from
    the configured authorization backend when executing an authenticated request.
    """

    credential_name: str
    character_id: int


class EsiRequest(msgspec.Struct, kw_only=True, forbid_unknown_fields=True):
    """An unnormalized submitted ESI request.

    `operation_id` must match an operation in the selected schema. Omitted, null,
    or `"latest"` compatibility dates select the newest date pinned for the job.
    `user_data` is an optional correlation string returned with the request.
    Parameter maps and `request_body` are checked by the facade, not this class.
    Runtime-owned headers and X-Pages page parameters must not be supplied.
    """

    operation_id: str
    user_data: str | msgspec.UnsetType = msgspec.UNSET
    compatibility_date: str | None | msgspec.UnsetType = msgspec.UNSET
    authorization: EsiAuthorization | msgspec.UnsetType = msgspec.UNSET
    path_parameters: dict[str, JsonValue] | msgspec.UnsetType = msgspec.UNSET
    query_parameters: dict[str, JsonValue] | msgspec.UnsetType = msgspec.UNSET
    header_parameters: dict[str, JsonValue] | msgspec.UnsetType = msgspec.UNSET
    request_body: JsonValue | msgspec.UnsetType = msgspec.UNSET


class EsiWarning(msgspec.Struct, kw_only=True):
    """A nonfatal warning associated with a result."""

    code: str
    message: str


class EsiError(msgspec.Struct, kw_only=True):
    """A structured error with optional sanitized server details.

    `outcome_unknown=True` means a state-changing request may have reached ESI
    without a confirmed outcome. Check the remote state before retrying it.
    """

    code: str
    message: str
    http_status: int | msgspec.UnsetType = msgspec.UNSET
    server_error: JsonValue | msgspec.UnsetType = msgspec.UNSET
    outcome_unknown: Literal[True] | msgspec.UnsetType = msgspec.UNSET


class EsiDetails(msgspec.Struct, kw_only=True):
    """Optional logical-request timing and response details.

    `elapsed` covers the logical workflow; `http_elapsed` is transport-reported
    timing when available, not necessarily all attempts. Paginated results expose
    `page_count` rather than individual response headers.
    """

    elapsed: timedelta
    http_elapsed: timedelta | None
    headers: dict[str, str] | msgspec.UnsetType = msgspec.UNSET
    page_count: int | msgspec.UnsetType = msgspec.UNSET


def _validate_success_status(status: object) -> None:
    """Reject missing, non-integer, and non-success HTTP statuses."""
    if (
        isinstance(status, bool)
        or not isinstance(status, int)
        or not 200 <= status <= 299
    ):
        raise ValueError("http_status must be an integer from 200 through 299")


class EsiSuccess(msgspec.Struct, kw_only=True, tag="success", tag_field="status"):
    """A successful ESI operation with an integer 2xx HTTP status."""

    data: JsonValue
    http_status: int
    received_at: datetime | None
    expires_at: datetime | None
    cache_status: CacheStatus
    details: EsiDetails | msgspec.UnsetType = msgspec.UNSET

    def __post_init__(self) -> None:
        """Validate the HTTP status and normalize timestamps to UTC."""
        _validate_success_status(self.http_status)
        if self.http_status == 204 and (
            self.data is not None or self.cache_status != "not-cacheable"
        ):
            raise ValueError("204 responses must have no body and cannot be cached")
        for field in ("received_at", "expires_at"):
            value = getattr(self, field)
            if value is not None:
                if value.utcoffset() is None:
                    raise ValueError(f"{field} must have a timezone")
                setattr(self, field, value.astimezone(UTC))


class EsiCacheStatus(
    msgspec.Struct, kw_only=True, tag="cache-status", tag_field="status"
):
    """Read-only cache state for one validated logical request."""

    cache_status: CacheCheckStatus
    expires_at: datetime | msgspec.UnsetType = msgspec.UNSET
    revalidatable: bool | msgspec.UnsetType = msgspec.UNSET

    def __post_init__(self) -> None:
        """Normalize an exposed expiry timestamp to UTC."""
        if isinstance(self.expires_at, datetime):
            if self.expires_at.utcoffset() is None:
                raise ValueError("expires_at must have a timezone")
            self.expires_at = self.expires_at.astimezone(UTC)


class EsiFailure(msgspec.Struct, kw_only=True, tag="error", tag_field="status"):
    """A failed or cancelled request."""

    error: EsiError


class EsiValid(msgspec.Struct, kw_only=True, tag="valid", tag_field="status"):
    """A request that passed validation."""


class EsiInvalid(msgspec.Struct, kw_only=True, tag="invalid", tag_field="status"):
    """A request that did not pass validation."""

    errors: list[EsiError]


class EsiResult(msgspec.Struct, kw_only=True):
    """A sanitized request correlated with its execution or validation result.

    `input_index` is the zero-based submitted record position. `request` retains
    submitted fields rather than effective defaults, or is null when no safe
    request object is available. Empty warnings are omitted. Workflows sanitize
    requests and errors before constructing this model.
    """

    input_index: int
    request: dict[str, JsonValue] | None
    result: EsiSuccess | EsiCacheStatus | EsiFailure | EsiValid | EsiInvalid
    warnings: list[EsiWarning] | msgspec.UnsetType = msgspec.UNSET

    def __post_init__(self) -> None:
        """Omit warnings when a result has none."""
        if isinstance(self.warnings, list) and not self.warnings:
            self.warnings = msgspec.UNSET
