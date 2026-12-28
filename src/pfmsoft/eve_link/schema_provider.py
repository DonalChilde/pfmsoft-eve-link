"""Live and cached ESI schema provider for eve-link."""

import asyncio
import shutil
import tempfile
from pathlib import Path
from typing import cast

import msgspec
from whenever import Instant

from pfmsoft.eve_link.errors import EveLinkError
from pfmsoft.eve_link.http import retry_after_detail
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
    CHANGELOG_URL = "https://esi.evetech.net/meta/changelog"
    # Pause between consecutive refresh fetches to avoid ESI rate limiting.
    FETCH_DELAY_SECONDS = 0.1

    def __init__(self, *, cache_directory: str | Path) -> None:
        """Create a provider rooted in an application schema directory."""
        self._manager = SchemaCacheManager(cache_directory=Path(cache_directory))

    @property
    def manager(self) -> SchemaCacheManager:
        """Return the cache manager owned by this provider."""
        return self._manager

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
        """Stage every advertised schema and publish one coherent cache set."""
        publication_claim = self._manager.begin_refresh()
        dates_response = await transport.send(
            HttpRequest(
                method="GET",
                url=self.COMPATIBILITY_DATES_URL,
            )
        )
        if dates_response.status != 200:
            raise SchemaProviderError(
                f"Compatibility-date refresh returned HTTP {dates_response.status}"
                + retry_after_detail(
                    status=dates_response.status,
                    deadline=dates_response.retry_after,
                )
            )
        try:
            date_data = msgspec.convert(
                dates_response.data, type=dict[str, object], strict=True
            )
        except msgspec.ValidationError as error:
            raise SchemaProviderError(
                "Compatibility-date response did not contain a valid JSON object"
            ) from error
        raw_dates = date_data.get("compatibility_dates")
        if not isinstance(raw_dates, list) or not raw_dates:
            raise SchemaProviderError("ESI returned no compatibility dates")
        raw_date_items = cast(list[object], raw_dates)
        dates_list: list[str] = []
        for value in raw_date_items:
            if not isinstance(value, str):
                raise SchemaProviderError("ESI returned an invalid compatibility date")
            dates_list.append(value)
        dates = tuple(dates_list)
        live_directory = self._manager.cache_directory
        live_directory.parent.mkdir(parents=True, exist_ok=True)
        staged_directory = Path(
            tempfile.mkdtemp(
                dir=live_directory.parent,
                prefix=f".{live_directory.name}.stage-",
            )
        )
        staged_manager = SchemaCacheManager(cache_directory=staged_directory)
        try:
            for compatibility_date in dates:
                await asyncio.sleep(self.FETCH_DELAY_SECONDS)
                schema_response = await transport.send(
                    HttpRequest(
                        method="GET",
                        url=self.SCHEMA_URL,
                        headers={"X-Compatibility-Date": compatibility_date},
                    )
                )
                fetched_at = Instant.now().format_iso()
                if schema_response.status != 200:
                    raise SchemaProviderError(
                        f"Schema refresh for {compatibility_date} returned "
                        f"HTTP {schema_response.status}"
                        + retry_after_detail(
                            status=schema_response.status,
                            deadline=schema_response.retry_after,
                        )
                    )
                try:
                    raw_schema = msgspec.convert(
                        schema_response.data, type=dict[str, object], strict=True
                    )
                except msgspec.ValidationError as error:
                    raise SchemaProviderError(
                        f"Schema refresh for {compatibility_date} did not contain "
                        "a valid JSON object"
                    ) from error
                raw_schema.setdefault("info", {})
                info = raw_schema["info"]
                if not isinstance(info, dict):
                    raise SchemaProviderError(
                        f"Schema response date does not match {compatibility_date}"
                    )
                try:
                    info_object = msgspec.convert(
                        info, type=dict[str, object], strict=True
                    )
                except msgspec.ValidationError as error:
                    raise SchemaProviderError(
                        f"Schema response info is invalid for {compatibility_date}"
                    ) from error
                if info_object.get("version") != compatibility_date:
                    raise SchemaProviderError(
                        f"Schema response date does not match {compatibility_date}"
                    )
                try:
                    staged_manager.save(
                        schema=EsiSchema.from_raw_schema(
                            raw_schema, timestamp=fetched_at
                        )
                    )
                except Exception as error:
                    raise SchemaProviderError(
                        f"Unable to stage schema {compatibility_date}: {error}"
                    ) from error
            staged_manager.save_compatibility_dates(dates)
            await asyncio.sleep(self.FETCH_DELAY_SECONDS)
            changelog_response = await transport.send(
                HttpRequest(method="GET", url=self.CHANGELOG_URL)
            )
            if changelog_response.status != 200:
                raise SchemaProviderError(
                    "Schema changelog refresh returned HTTP "
                    f"{changelog_response.status}"
                    + retry_after_detail(
                        status=changelog_response.status,
                        deadline=changelog_response.retry_after,
                    )
                )
            try:
                staged_manager.save_changelog(changelog_response.data)
            except Exception as error:
                raise SchemaProviderError(
                    f"Unable to stage schema changelog: {error}"
                ) from error
            try:
                self._manager.publish_directory(
                    staged_directory, claim=publication_claim
                )
            except ValueError as error:
                raise SchemaProviderError(
                    f"Schema refresh was superseded: {error}"
                ) from error
        finally:
            if staged_directory.exists():
                shutil.rmtree(staged_directory)
        return dates
