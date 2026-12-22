"""Schema cache manager for local ESI schema JSON files.

Provides a file-based cache for `EsiSchema` objects keyed by compatibility date.
`fetch_updates()` is a synchronous legacy fetch helper; the public facade uses
`SchemaProvider` for scheduled async refresh and coherent cache publication.
"""

import os
import re
import shutil
import uuid
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import msgspec
from httpx2 import Client
from whenever import Instant

from pfmsoft.eve_link.schema.helpers.fetch import (
    TimestampedCompatibilityDates,
    fetch_compatibility_dates,
    fetch_schema,
)
from pfmsoft.eve_link.schema.helpers.schema_files import (
    default_file_name_for_cached_schema,
)
from pfmsoft.eve_link.schema.models import EsiSchema
from pfmsoft.eve_link.snippets.eve_downtime import previous_downtime

_SCHEMA_FILE_RE = re.compile(
    r"^schema_(?P<compatibility_date>\d{4}-\d{2}-\d{2})_(?P<timestamp>\d+|None)_esi_schema\.json$"
)


@dataclass(slots=True, frozen=True, kw_only=True)
class _ParsedCacheFileName:
    """Structured representation of a recognized cache file name."""

    compatibility_date: str
    timestamp: int | None


@dataclass(slots=True, frozen=True, kw_only=True)
class SchemaCacheEntry:
    """Metadata describing a cached schema entry.

    Attributes:
        compatibility_date: Compatibility date for the schema in YYYY-MM-DD.
        timestamp: Fetch timestamp as ISO 8601 string when available.
    """

    compatibility_date: str
    timestamp: str | None


class SchemaCacheManager:
    """Manage persisted ESI schema cache files in a single directory.

    The cache manager handles reading and writing schema files, as well as
    maintaining a list of valid compatibility dates. It provides methods to fetch
    and cache schemas for all known compatibility dates.
    """

    def __init__(self, *, cache_directory: Path) -> None:
        """Initialize a cache manager.

        Args:
            cache_directory: Directory containing cached schema JSON files.
        """
        self._cache_directory = cache_directory
        self._compatibility_dates: TimestampedCompatibilityDates | None = None
        self._load_compatibility_dates()

    def _compatibility_dates_path(self) -> Path:
        """Return the path to the cached compatibility dates file."""
        return self._cache_directory / "compatibility_dates.json"

    def _fetch_compatibility_dates(self, session: Client) -> None:
        """Fetch the list of compatibility dates from ESI.

        Args:
            session: An instance of httpx2.Client for making HTTP requests.
        """
        compatibility_dates = fetch_compatibility_dates(session=session)
        self._compatibility_dates_path().write_text(
            compatibility_dates.serialize(indent=2), encoding="utf-8"
        )
        self._compatibility_dates = compatibility_dates

    def _load_compatibility_dates(self) -> None:
        """Load and cache the list of compatibility dates from disk."""
        self._cache_directory.mkdir(parents=True, exist_ok=True)
        if self._compatibility_dates_path().exists():
            self._compatibility_dates = TimestampedCompatibilityDates.deserialize(
                self._compatibility_dates_path().read_text(encoding="utf-8")
            )
        else:
            self._compatibility_dates = None

    def _ensure_compatibility_dates(self, session: Client) -> None:
        """Ensure that compatibility dates are loaded and current, fetching from ESI if necessary.

        Args:
            session: An instance of httpx2.Client for making HTTP requests.
        """
        if self._compatibility_dates is None:
            self._fetch_compatibility_dates(session=session)
            return
        if self._compatibility_dates.timestamp_instant < previous_downtime():
            self._fetch_compatibility_dates(session=session)

    @property
    def valid_compatibility_dates(self) -> tuple[str, ...]:
        """Return the list of valid compatibility dates.

        Returns:
            Tuple of compatibility dates in YYYY-MM-DD format.
        """
        if self._compatibility_dates is None:
            raise RuntimeError(
                "Compatibility dates have not been loaded. Call "
                "fetch_updates(session) first."
            )
        return self._compatibility_dates.compatibility_dates

    @property
    def cache_directory(self) -> Path:
        """Return the configured cache directory path."""
        return self._cache_directory

    @contextmanager
    def _lock(self, *, exclusive: bool) -> Generator[None]:
        lock_path = self._cache_directory.parent / (
            f".{self._cache_directory.name}.lock"
        )
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        with lock_path.open("a+b") as lock_file:
            if os.name == "posix":
                import fcntl

                operation = fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH
                fcntl.flock(lock_file.fileno(), operation)
                try:
                    yield
                finally:
                    fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)
            elif os.name == "nt":
                import msvcrt

                lock_file.seek(0)
                mode = msvcrt.LK_LOCK
                msvcrt.locking(lock_file.fileno(), mode, 1)
                try:
                    yield
                finally:
                    lock_file.seek(0)
                    msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                raise OSError("schema cache locking is unsupported on this platform")

    def begin_refresh(self) -> int:
        """Claim a monotonically newer staged schema publication."""
        claim_path = self._cache_directory.parent / (
            f".{self._cache_directory.name}.refresh"
        )
        with self._lock(exclusive=True):
            try:
                claim = int(claim_path.read_text(encoding="utf-8"))
            except FileNotFoundError:
                claim = 0
            except ValueError as error:
                raise ValueError("Invalid schema refresh claim") from error
            claim += 1
            claim_path.write_text(str(claim), encoding="utf-8")
            return claim

    def publish_directory(self, staged_directory: Path, *, claim: int) -> None:
        """Atomically replace the coherent cache set behind a shared lock."""
        staged_directory = staged_directory.resolve()
        live_directory = self._cache_directory.resolve()
        if staged_directory.parent != live_directory.parent:
            raise ValueError("staged schema cache must be a sibling directory")
        backup_directory = live_directory.parent / (
            f".{live_directory.name}.backup-{uuid.uuid4()}"
        )
        with self._lock(exclusive=True):
            claim_path = self._cache_directory.parent / (
                f".{self._cache_directory.name}.refresh"
            )
            try:
                current_claim = int(claim_path.read_text(encoding="utf-8"))
            except (FileNotFoundError, ValueError) as error:
                raise ValueError("Invalid schema refresh claim") from error
            if current_claim != claim:
                raise ValueError("Schema refresh was superseded by newer work")
            had_live = live_directory.exists()
            if had_live:
                os.replace(live_directory, backup_directory)
            try:
                os.replace(staged_directory, live_directory)
            except Exception:
                if had_live:
                    os.replace(backup_directory, live_directory)
                raise
            if had_live:
                shutil.rmtree(backup_directory)
            self._load_compatibility_dates()

    def save_compatibility_dates(self, dates: tuple[str, ...]) -> None:
        """Record a successful advertised compatibility-date check."""
        checked = TimestampedCompatibilityDates(
            compatibility_dates=dates,
            timestamp=Instant.now().format_iso(),
        )
        with self._lock(exclusive=True):
            self._cache_directory.mkdir(parents=True, exist_ok=True)
            self._compatibility_dates_path().write_text(
                checked.serialize(indent=2), encoding="utf-8"
            )
            self._compatibility_dates = checked

    def compatibility_dates_checked_at(self) -> datetime | None:
        """Return the persisted successful compatibility-date check time."""
        with self._lock(exclusive=False):
            self._load_compatibility_dates()
            if self._compatibility_dates is None:
                return None
            return self._compatibility_dates.timestamp_instant.to_stdlib()

    def save(self, *, schema: EsiSchema) -> SchemaCacheEntry:
        """Save a schema to cache, replacing any existing entry for its date.

        Args:
            schema: Schema to cache.

        Returns:
            Metadata for the saved cache entry.
        """
        with self._lock(exclusive=True):
            self._cache_directory.mkdir(parents=True, exist_ok=True)
            for existing_path in self._files_for_compatibility_date(
                compatibility_date=schema.compatibility_date
            ):
                existing_path.unlink(missing_ok=True)

            output_name = default_file_name_for_cached_schema(schema)
            output_path = self._cache_directory / output_name
            output_path.write_text(schema.serialize(), encoding="utf-8")

            return SchemaCacheEntry(
                compatibility_date=schema.compatibility_date,
                timestamp=schema.timestamp,
            )

    def save_changelog(self, changelog: object) -> None:
        """Persist one staged or live schema changelog."""
        with self._lock(exclusive=True):
            self._cache_directory.mkdir(parents=True, exist_ok=True)
            (self._cache_directory / "changelog.json").write_bytes(
                msgspec.json.encode(changelog)
            )

    def load_changelog(self) -> object:
        """Load the changelog published with the current schema set."""
        with self._lock(exclusive=False):
            try:
                content = (self._cache_directory / "changelog.json").read_bytes()
            except FileNotFoundError as error:
                raise FileNotFoundError(
                    "No cached schema changelog is available"
                ) from error
            return msgspec.json.decode(content)

    def load(self, *, compatibility_date: str) -> EsiSchema:
        """Load a cached schema by compatibility date.

        Args:
            compatibility_date: Date key in YYYY-MM-DD format.

        Returns:
            Loaded EsiSchema.

        Raises:
            FileNotFoundError: If no cached schema exists for the date.
            ValueError: If multiple cached files exist for the same date.
        """
        with self._lock(exclusive=False):
            matching_files = self._files_for_compatibility_date(
                compatibility_date=compatibility_date
            )
            if not matching_files:
                raise FileNotFoundError(
                    f"No cached schema found for compatibility date {compatibility_date}."
                )
            if len(matching_files) > 1:
                raise ValueError(
                    "Multiple cached schemas found for compatibility date "
                    f"{compatibility_date}."
                )
            json_string = matching_files[0].read_text(encoding="utf-8")
            return EsiSchema.deserialize(json_string)

    def list_entries(self) -> list[SchemaCacheEntry]:
        """List recognized schema filenames without validating document contents.

        Returns:
            Sorted list of cache entries by compatibility_date then timestamp.
        """
        with self._lock(exclusive=False):
            entries: list[SchemaCacheEntry] = []
            for cache_file in self._iter_cache_files():
                parsed = self._parse_cache_file_name(cache_file.name)
                if parsed is None:
                    continue
                entries.append(
                    SchemaCacheEntry(
                        compatibility_date=parsed.compatibility_date,
                        timestamp=(
                            Instant.from_timestamp(
                                parsed.timestamp, unit="nanosecond"
                            ).format_iso()
                            if parsed.timestamp is not None
                            else None
                        ),
                    )
                )

            return sorted(
                entries,
                key=lambda item: (
                    item.compatibility_date,
                    item.timestamp is None,
                    item.timestamp or "",
                ),
            )

    def latest_entry(self) -> SchemaCacheEntry:
        """Return the latest cached schema entry by compatibility date.

        Returns:
            The latest SchemaCacheEntry.

        Raises:
            ValueError: If no cached schema entries exist.
        """
        entries = self.list_entries()
        if not entries:
            raise ValueError(
                "No cached schema entries found. Please fetch and cache schemas first."
            )
        return max(entries, key=lambda entry: entry.compatibility_date)

    def latest_schema(self) -> EsiSchema:
        """Return the latest cached schema by compatibility date.

        Returns:
            The latest EsiSchema.

        Raises:
            ValueError: If no cached schema entries exist.
        """
        latest_entry = self.latest_entry()
        return self.load(compatibility_date=latest_entry.compatibility_date)

    def clear_date(self, *, compatibility_date: str) -> int:
        """Delete cached schema file(s) for one compatibility date.

        Args:
            compatibility_date: Date key in YYYY-MM-DD format.

        Returns:
            Number of deleted files.
        """
        with self._lock(exclusive=True):
            deleted = 0
            for cache_file in self._files_for_compatibility_date(
                compatibility_date=compatibility_date
            ):
                cache_file.unlink(missing_ok=True)
                deleted += 1
            return deleted

    def clear_all(self) -> int:
        """Delete all recognized cached schema files.

        Returns:
            Number of deleted files.
        """
        with self._lock(exclusive=True):
            deleted = 0
            for cache_file in self._iter_cache_files():
                if self._parse_cache_file_name(cache_file.name) is None:
                    continue
                cache_file.unlink(missing_ok=True)
                deleted += 1
            return deleted

    def fetch_updates(
        self,
        session: Client,
    ) -> None:
        """Fetch compatibility dates and cache missing schemas synchronously.

        This method ensures the latest available compatibility dates are fetched and
        cached, and then fetches and caches any missing schemas from the EVE Online API
        for those dates. Existing cached dates are skipped, not refreshed. Use the
        facade's `schema.refresh()` for a complete scheduled publication.

        Args:
            session: An instance of httpx2.Client for making HTTP requests.

        Raises:
            httpx2.HTTPError: If any HTTP request fails.
        """
        self._ensure_compatibility_dates(session=session)
        entries = self.list_entries()
        cached_dates = {entry.compatibility_date for entry in entries}

        for compatibility_date in self.valid_compatibility_dates:
            if compatibility_date in cached_dates:
                continue  # Skip already cached dates
            # Fetch the latest schema for the compatibility date
            timestamped_schema = fetch_schema(
                session=session, schema_as_of=compatibility_date
            )
            # Save the fetched schema to the cache
            self.save(
                schema=EsiSchema.from_raw_schema(
                    raw_schema=timestamped_schema.schema,
                    timestamp=timestamped_schema.timestamp,
                )
            )

    def _iter_cache_files(self) -> list[Path]:
        """Return sorted files in the cache directory.

        Missing directories produce an empty list.
        """
        if not self._cache_directory.exists():
            return []
        return sorted(
            path for path in self._cache_directory.iterdir() if path.is_file()
        )

    def _files_for_compatibility_date(self, *, compatibility_date: str) -> list[Path]:
        """Return cache files matching one compatibility date."""
        matching_files: list[Path] = []
        for cache_file in self._iter_cache_files():
            parsed = self._parse_cache_file_name(cache_file.name)
            if parsed is None:
                continue
            if parsed.compatibility_date == compatibility_date:
                matching_files.append(cache_file)
        return matching_files

    def _parse_cache_file_name(self, file_name: str) -> _ParsedCacheFileName | None:
        """Parse cache file names that follow the schema cache naming convention."""
        match = _SCHEMA_FILE_RE.match(file_name)
        if match is None:
            return None
        timestamp_string = match.group("timestamp")
        timestamp: int | None
        if timestamp_string == "None":
            timestamp = None
        else:
            timestamp = int(timestamp_string)

        return _ParsedCacheFileName(
            compatibility_date=match.group("compatibility_date"),
            timestamp=timestamp,
        )
