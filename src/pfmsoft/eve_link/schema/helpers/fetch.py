"""Module for fetching the ESI OpenAPI schema and compatibility dates."""

import json
import logging
from dataclasses import dataclass
from datetime import datetime
from typing import TypedDict, cast

import msgspec
from httpx2 import Client
from whenever import Instant

logger = logging.getLogger(__name__)
COMPATIBILITY_DATES_URL = "https://esi.evetech.net/meta/compatibility-dates"
ESI_SCHEMA_URL = "https://esi.evetech.net/meta/openapi.json"
ESI_SCHEMA_CHANGELOG_URL = "https://esi.evetech.net/meta/changelog"


@dataclass(slots=True, kw_only=True, frozen=True)
class TimestampedSchema:
    """Represents a schema with an associated timestamp."""

    schema: dict[str, object]
    """The downloaded schema data as a dictionary, typically representing the OpenAPI 
        schema fetched from the ESI API."""
    timestamp: str
    """The timestamp associated with the schema, representing the timestamp when the 
        schema was fetched as an ISO 8601 string."""

    @classmethod
    def deserialize(cls, json_string: str) -> TimestampedSchema:
        """Deserialize a JSON string into a TimestampedSchema instance."""
        value: object = json.loads(json_string)
        try:
            envelope = msgspec.convert(value, type=dict[str, object], strict=True)
        except msgspec.ValidationError as error:
            raise TypeError("Invalid timestamped schema JSON") from error
        schema_value = envelope.get("schema")
        timestamp = envelope.get("timestamp")
        try:
            schema = msgspec.convert(schema_value, type=dict[str, object], strict=True)
        except msgspec.ValidationError as error:
            raise TypeError("Invalid timestamped schema JSON") from error
        if not isinstance(timestamp, str):
            raise TypeError("Invalid timestamped schema JSON")
        return cls(schema=schema, timestamp=timestamp)

    def serialize(self, indent: int | None = None) -> str:
        """Serialize the TimestampedSchema instance into a JSON string."""
        return json.dumps(
            {"schema": self.schema, "timestamp": self.timestamp},
            indent=indent,
        )

    @property
    def timestamp_instant(self) -> Instant:
        """Return the timestamp as an Instant object."""
        return Instant.parse_iso(self.timestamp)


@dataclass(slots=True, kw_only=True, frozen=True)
class TimestampedCompatibilityDates:
    """Represents a list of compatibility dates with an associated timestamp."""

    compatibility_dates: tuple[str, ...]
    """The tuple of compatibility dates, typically fetched from the ESI API."""
    timestamp: str
    """The timestamp associated with the compatibility dates, representing the 
        timestamp when the dates were fetched as an ISO 8601 string."""

    @classmethod
    def deserialize(cls, json_string: str) -> TimestampedCompatibilityDates:
        """Deserialize a JSON string into a TimestampedCompatibilityDates instance."""
        value: object = json.loads(json_string)
        try:
            envelope = msgspec.convert(value, type=dict[str, object], strict=True)
        except msgspec.ValidationError as error:
            raise TypeError("Invalid compatibility-dates JSON") from error
        compatibility_dates = envelope.get("compatibility_dates")
        timestamp = envelope.get("timestamp")
        if not isinstance(compatibility_dates, list) or not isinstance(timestamp, str):
            raise TypeError("Invalid compatibility-dates JSON")
        dates: list[str] = []
        for item in cast(list[object], compatibility_dates):
            if not isinstance(item, str):
                raise TypeError("Invalid compatibility-dates JSON")
            dates.append(item)
        return cls(
            compatibility_dates=tuple(dates),
            timestamp=timestamp,
        )

    def serialize(self, indent: int | None = None) -> str:
        """Serialize the TimestampedCompatibilityDates instance into a JSON string."""
        return json.dumps(
            {
                "compatibility_dates": list(self.compatibility_dates),
                "timestamp": self.timestamp,
            },
            indent=indent,
        )

    @property
    def timestamp_instant(self) -> Instant:
        """Return the timestamp as an Instant object."""
        return Instant.parse_iso(self.timestamp)


def fetch_schema(
    session: Client, *, schema_as_of: str, url: str = ESI_SCHEMA_URL
) -> TimestampedSchema:
    """Fetch the ESI OpenAPI schema for a given date.

    Dates cannot be in the future. And the most recent available is
    the date of the last downtime, since the schema is updated at downtime (currently
    11:00 UTC).

    The returned schema will be for the most current schema on the schema_as_of
    date. The schema is returned as a dictionary, and the timestamp is returned as an
    integer representing the timestamp when the schema was fetched in nanoseconds.

    Args:
        session (Client): An instance of httpx2.Client to make the HTTP request.
        schema_as_of (str): The date for which to fetch the schema,
            in the format YYYY-MM-DD.
        url (str): The URL to fetch the schema from. Defaults to ESI_SCHEMA_URL.

    Returns:
        TimestampedSchema: An object containing the fetched schema and its associated
            timestamp.

    Raises:
        httpx2.HTTPError: If the HTTP request fails or returns a non-success status code.
        ValueError: If the response cannot be parsed as JSON or if the compatibility
            date is invalid.
    """
    try:
        params = {"compatibility_date": schema_as_of}
        response = session.get(url, params=params)
        response.raise_for_status()
        schema_data = response.json()
        timestamp = (
            Instant.now().format_iso()
        )  # Get the current timestamp in ISO 8601 format
        logger.info(
            "Fetched schema for date %s with timestamp %s",
            schema_as_of,
            timestamp,
        )
        return TimestampedSchema(schema=schema_data, timestamp=timestamp)
    except Exception as e:
        logger.error("Error fetching schema: %s, with date %s", e, schema_as_of)
        raise


class CompatibilityDatesResponse(TypedDict):
    """Typed HTTP compatibility-date response."""

    compatibility_dates: list[str]


def fetch_compatibility_dates(session: Client) -> TimestampedCompatibilityDates:
    """Fetch the list of compatibility dates from the ESI API.

    Args:
        session (Client): An instance of httpx2.Client to make the HTTP request.

    Returns:
        TimestampedCompatibilityDates: An object containing the fetched compatibility
            dates and their associated timestamp.

    Raises:
        httpx2.HTTPError: If the HTTP request fails or returns a non-success status code.
        ValueError: If the response cannot be parsed as JSON or if the compatibility
            dates are invalid.
    """
    try:
        response = session.get(COMPATIBILITY_DATES_URL)
        response.raise_for_status()
        dates: CompatibilityDatesResponse = response.json()
        # Check that all items in the list are dates in string format (YYYY-MM-DD)
        for date_str in dates["compatibility_dates"]:
            try:
                datetime.strptime(date_str, "%Y-%m-%d").date()
            except ValueError as e:
                raise ValueError(
                    f"Invalid date format in compatibility dates: {date_str}"
                ) from e
        return TimestampedCompatibilityDates(
            compatibility_dates=tuple(dates["compatibility_dates"]),
            timestamp=Instant.now().format_iso(),
        )
    except Exception as e:
        logger.error("Error fetching compatibility dates: %s", e)
        raise


def fetch_schema_changelog(
    session: Client, *, url: str = ESI_SCHEMA_CHANGELOG_URL
) -> dict[str, list[str]]:
    """Fetch the ESI OpenAPI schema changelog for a given compatibility date."""
    try:
        response = session.get(url)
        response.raise_for_status()
        changelog_data = response.json()
        logger.info("Fetched schema changelog")
        return changelog_data
    except Exception as e:
        logger.error("Error fetching schema changelog: %s", e)
        raise
