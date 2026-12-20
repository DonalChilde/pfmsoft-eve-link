"""Recursive server-error redaction helpers."""

from collections.abc import Mapping
from typing import Any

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


def _is_json_value(value: object) -> bool:
    if value is None or isinstance(value, (str, int, float, bool)):
        return True
    if isinstance(value, Mapping):
        return all(
            isinstance(key, str) and _is_json_value(item) for key, item in value.items()
        )
    if isinstance(value, list):
        return all(_is_json_value(item) for item in value)
    return False


def redact_server_error(
    value: object, *, sensitive_values: tuple[str, ...] = ()
) -> Any | None:
    """Return sanitized JSON or None for non-JSON/non-object server values."""
    if not _is_json_value(value):
        return None

    secrets = tuple(value for value in sensitive_values if value)

    def redact(item: object) -> object:
        if isinstance(item, Mapping):
            return {
                key: REDACTED
                if isinstance(key, str) and key.casefold() in REDACTED_KEYS
                else redact(child)
                for key, child in item.items()
            }
        if isinstance(item, list):
            return [redact(child) for child in item]
        if isinstance(item, str):
            for secret in secrets:
                item = item.replace(secret, REDACTED)
        return item

    if not isinstance(value, (dict, list)):
        return None
    return redact(value)
