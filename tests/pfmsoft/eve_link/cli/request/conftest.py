"""Shared request CLI settings and cached schema."""

from pathlib import Path

import pytest

from pfmsoft.eve_link.configuration import (
    EveLinkSettings,
    LoggingSettings,
    SchedulerSettings,
)
from pfmsoft.eve_link.schema_provider import SchemaProvider


@pytest.fixture
def cli_settings(tmp_path: Path) -> EveLinkSettings:
    """Provide an isolated application directory with one cached schema."""
    settings = EveLinkSettings(
        application_directory=tmp_path / "app",
        scheduler=SchedulerSettings(),
        logging=LoggingSettings(),
    )
    SchemaProvider(
        cache_directory=settings.application_directory / "schema_cache"
    ).save_raw_schema(
        {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "servers": [{"url": "https://esi.evetech.net"}],
            "paths": {
                "/status/": {
                    "get": {
                        "operationId": "GetStatus",
                        "responses": {"200": {"description": "ok"}},
                    }
                }
            },
        }
    )
    return settings
