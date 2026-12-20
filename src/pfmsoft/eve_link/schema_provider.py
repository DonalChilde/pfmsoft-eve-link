"""Live and cached ESI schema provider for the rewrite."""

from pathlib import Path

from pfmsoft.eve_link.errors import EveLinkError
from pfmsoft.eve_link.protocols import HttpRequest, HttpTransport
from pfmsoft.eve_link.schema.cache.schema_cache_disk import SchemaCacheManager
from pfmsoft.eve_link.schema.models import EsiSchema
from pfmsoft.eve_link.schema_selection import SchemaSelection


class SchemaProviderError(EveLinkError):
    """Report schema discovery or initialization failure."""


class SchemaCacheEmptyError(SchemaProviderError):
    """Report that schema initialization requires a first refresh."""


class SchemaProvider:
    """Load cached schemas and refresh them through protocol HTTP."""

    COMPATIBILITY_DATES_URL = "https://esi.evetech.net/meta/compatibility-dates"
    SCHEMA_URL = "https://esi.evetech.net/meta/openapi.json"

    def __init__(self, *, cache_directory: str | Path) -> None:
        """Create a provider rooted in an application schema directory."""
        self._manager = SchemaCacheManager(cache_directory=Path(cache_directory))

    def save_raw_schema(self, raw_schema: dict[str, object]) -> None:
        """Save one raw schema to the existing cache manager."""
        try:
            schema = EsiSchema.from_raw_schema(raw_schema)
            self._manager.save(schema=schema)
        except Exception as error:
            raise SchemaProviderError(f"Unable to save schema: {error}") from error

    async def initialize(self) -> SchemaSelection:
        """Initialize selection from existing cache entries without network use."""
        entries = self._manager.list_entries()
        available = tuple(entry.compatibility_date for entry in entries)
        if not available:
            raise SchemaCacheEmptyError(
                "No cached schema compatibility dates are available"
            )

        def loader(date: str) -> dict[str, object]:
            try:
                return self._manager.load(compatibility_date=date).dereferenced_schema
            except Exception as error:
                raise SchemaProviderError(
                    f"Unable to load cached schema {date}: {error}"
                ) from error

        return SchemaSelection(
            available_dates=available,
            loader=loader,
        )

    async def refresh(self, transport: HttpTransport) -> tuple[str, ...]:
        """Fetch compatibility dates and cache every missing advertised schema."""
        dates_response = await transport.send(
            HttpRequest(
                method="GET",
                url=self.COMPATIBILITY_DATES_URL,
            )
        )
        if dates_response.status != 200:
            raise SchemaProviderError(
                f"Compatibility-date refresh returned HTTP {dates_response.status}"
            )
        if not isinstance(dates_response.data, dict):
            raise SchemaProviderError(
                "Compatibility-date response did not contain a JSON object"
            )
        raw_dates = dates_response.data.get("compatibility_dates")
        if not isinstance(raw_dates, list) or not raw_dates:
            raise SchemaProviderError("ESI returned no compatibility dates")
        if not all(isinstance(value, str) for value in raw_dates):
            raise SchemaProviderError("ESI returned an invalid compatibility date")

        dates = tuple(raw_dates)
        cached_dates = {
            entry.compatibility_date for entry in self._manager.list_entries()
        }
        for compatibility_date in dates:
            if compatibility_date in cached_dates:
                continue
            schema_response = await transport.send(
                HttpRequest(
                    method="GET",
                    url=self.SCHEMA_URL,
                    headers={"X-Compatibility-Date": compatibility_date},
                )
            )
            if schema_response.status != 200:
                raise SchemaProviderError(
                    f"Schema refresh for {compatibility_date} returned "
                    f"HTTP {schema_response.status}"
                )
            if not isinstance(schema_response.data, dict):
                raise SchemaProviderError(
                    f"Schema refresh for {compatibility_date} returned no JSON object"
                )
            raw_schema = dict(schema_response.data)
            raw_schema.setdefault("info", {})
            info = raw_schema["info"]
            if not isinstance(info, dict) or info.get("version") != compatibility_date:
                raise SchemaProviderError(
                    f"Schema response date does not match {compatibility_date}"
                )
            self.save_raw_schema(raw_schema)
        return dates
