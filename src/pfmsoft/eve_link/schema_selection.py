"""Compatibility-date selection and operation-index pinning."""

from collections.abc import Callable
from datetime import date

from pfmsoft.eve_link.errors import EveLinkError
from pfmsoft.eve_link.schema.operation_index import (
    OperationIndex,
    SchemaIndexError,
    build_operation_index,
)


class SchemaSelectionError(EveLinkError):
    """Report an unavailable or invalid compatibility-date selection."""


def _validate_compatibility_date(value: str) -> None:
    if value == "latest":
        return
    if value != value.strip():
        raise SchemaSelectionError("Compatibility date must be an ISO date or 'latest'")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as error:
        raise SchemaSelectionError(
            f"Compatibility date '{value}' is malformed"
        ) from error
    if parsed.isoformat() != value:
        raise SchemaSelectionError(f"Compatibility date '{value}' is malformed")


def select_schema_index(
    selector: str | None,
    *,
    available_dates: tuple[str, ...],
    loader: Callable[[str], object],
) -> OperationIndex:
    """Resolve and pin one schema snapshot to an OperationIndex."""
    if not available_dates:
        raise SchemaSelectionError("No cached schema compatibility dates are available")
    if selector is None:
        selector = "latest"
    if not isinstance(selector, str):
        raise SchemaSelectionError("Compatibility date must be a string or 'latest'")
    _validate_compatibility_date(selector)

    if selector == "latest":
        resolved = max(available_dates)
    else:
        resolved = selector
    if resolved not in available_dates:
        raise SchemaSelectionError(f"Compatibility date {resolved} is unavailable")

    try:
        schema = loader(resolved)
        index = build_operation_index(schema)
    except (FileNotFoundError, OSError) as error:
        raise SchemaSelectionError(
            f"Unable to load schema compatibility date {resolved}: {error}"
        ) from error
    except (SchemaIndexError, ValueError, TypeError) as error:
        raise SchemaSelectionError(
            f"Unable to build schema compatibility date {resolved}: {error}"
        ) from error
    if index.compatibility_date != resolved:
        raise SchemaSelectionError(
            f"Loaded schema date {index.compatibility_date} does not match "
            f"pinned date {resolved}"
        )
    return index


class SchemaSelection:
    """Cache pinned operation indexes for repeated requests."""

    def __init__(
        self,
        *,
        available_dates: tuple[str, ...],
        loader: Callable[[str], object],
    ) -> None:
        """Create a pinned-index provider."""
        self.available_dates = available_dates
        self._loader = loader
        self._indexes: dict[str, OperationIndex] = {}

    def select(self, selector: str | None) -> OperationIndex:
        """Resolve and reuse an operation index for one pinned date."""
        resolved_selector = "latest" if selector is None else selector
        resolved_date = (
            max(self.available_dates)
            if resolved_selector == "latest" and self.available_dates
            else resolved_selector
        )
        if (
            isinstance(resolved_date, str)
            and resolved_date in self.available_dates
            and resolved_date in self._indexes
        ):
            return self._indexes[resolved_date]
        index = select_schema_index(
            resolved_selector,
            available_dates=self.available_dates,
            loader=self._loader,
        )
        self._indexes[index.compatibility_date] = index
        return index
