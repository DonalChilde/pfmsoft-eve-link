"""Shared request CLI settings and cached schema."""

import json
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


@pytest.fixture
def paged_schema(tmp_path: Path) -> Path:
    """Provide an X-Pages schema for CLI pagination tests."""
    path = tmp_path / "paged.json"
    path.write_text(
        json.dumps(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "paths": {
                    "/orders/": {
                        "get": {
                            "operationId": "GetOrders",
                            "parameters": [
                                {
                                    "name": "page",
                                    "in": "query",
                                    "schema": {"type": "integer"},
                                }
                            ],
                            "responses": {"200": {"headers": {"X-Pages": {}}}},
                        }
                    }
                },
            }
        ),
        encoding="utf-8",
    )
    return path
