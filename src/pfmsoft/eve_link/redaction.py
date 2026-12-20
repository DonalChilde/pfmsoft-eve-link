"""Recursive server-error redaction helpers."""

from collections.abc import Mapping
from typing import TypeGuard, cast

type RedactedJson = (
    str | int | float | bool | None | list[RedactedJson] | dict[str, RedactedJson]
)

REDACTED = "[REDACTED]"
REDACTED_KEYS = frozenset(
    {
        "authorization",
        "proxy-authorization",
        "x-api-key",
        "api-key",
        "access-token",
        "refresh-token",
        "client-secret",
    }
)


def _is_json_value(value: object) -> TypeGuard[RedactedJson]:
    if value is None or isinstance(value, (str, int, float, bool)):
        return True
    if isinstance(value, Mapping):
        mapping = cast(Mapping[object, object], value)
        return all(
            isinstance(key, str) and _is_json_value(item)
            for key, item in mapping.items()
        )
    if isinstance(value, list):
        items = cast(list[object], value)
        return all(_is_json_value(item) for item in items)
    return False


def redact_server_error(
    value: object, *, sensitive_values: tuple[str, ...] = ()
) -> RedactedJson | None:
    """Return sanitized JSON or None for non-JSON/non-object server values."""
    if not _is_json_value(value):
        return None

    secrets = tuple(value for value in sensitive_values if value)

    def redact(item: RedactedJson) -> RedactedJson:
        if isinstance(item, Mapping):
            return {
                key: REDACTED if key.casefold() in REDACTED_KEYS else redact(child)
                for key, child in cast(dict[str, RedactedJson], item).items()
            }
        if isinstance(item, list):
            return [redact(child) for child in cast(list[RedactedJson], item)]
        if isinstance(item, str):
            for secret in secrets:
                item = item.replace(secret, REDACTED)
        return item

    if not isinstance(value, (dict, list)):
        return None
    return redact(value)
