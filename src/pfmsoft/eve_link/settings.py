"""Settings module for the Eve ESI Link application."""

import logging
from dataclasses import dataclass
from pathlib import Path
from uuid import NAMESPACE_DNS, uuid5

from pfmsoft.eve_auth_manager.settings import EveAuthManagerSettings
from pfmsoft.eve_auth_manager.settings import get_settings as get_auth_manager_settings

from pfmsoft.eve_link import __app_name__, __url__, __version__
from pfmsoft.eve_link.configuration import get_settings as get_rewrite_settings

logger = logging.getLogger(__name__)
# Typical application settings
USER_AGENT = f"{__app_name__}/{__version__} ({__url__})"
APP_DOMAIN = f"{__app_name__}"
APP_NAMESPACE = uuid5(NAMESPACE_DNS, __app_name__)
ENV_PREFIX = __app_name__.replace(".", "_").replace("-", "_").upper() + "_"
SETTINGS_KEY = ENV_PREFIX + "SETTINGS"

# ESI API URLs
COMPATIBILITY_DATES_URL = "https://esi.evetech.net/meta/compatibility-dates"
"""URL to fetch the list of compatibility dates from the ESI API."""
ESI_SCHEMA_URL = "https://esi.evetech.net/meta/openapi.json"
"""URL to fetch ESI OpenAPI schema."""
ESI_SCHEMA_CHANGELOG_URL = "https://esi.evetech.net/meta/changelog"
"""URL to fetch ESI schema changelog."""


@dataclass(slots=True, kw_only=True)
class EsiLinkSettings:
    """Configuration settings for the Eve ESI Link application."""

    application_directory: Path
    logging_directory: Path
    schema_cache_directory: Path
    # Eve Auth Manager settings
    eve_auth_manager_settings: EveAuthManagerSettings
    # API Request settings
    max_rate: float = 50.0
    time_period: float = 1.0


def get_settings(
    application_directory: Path | None = None,
) -> EsiLinkSettings:
    """Build runtime settings from a Pydantic settings model or application directory.

    Args:
        application_directory (Path | None): Optional application directory path.
            If not provided, the default application directory is used.

    Returns:
        Runtime settings dataclass used by the application.

    Raises:
        ValueError: If the provided application directory exists but is not a directory.
    """
    rewrite_settings = get_rewrite_settings(application_directory)
    application_directory = rewrite_settings.application_directory
    application_directory = application_directory.expanduser().resolve()
    if application_directory.exists() and not application_directory.is_dir():
        raise ValueError(
            f"Application directory '{application_directory}' exists but is not a directory."
        )
    settings = _initialize_settings(application_directory)
    return settings


def _initialize_settings(application_directory: Path) -> EsiLinkSettings:
    """Build default runtime settings.

    Also ensures that the application directories exist.
    """
    settings = EsiLinkSettings(
        application_directory=application_directory,
        logging_directory=application_directory / "logs",
        schema_cache_directory=application_directory / "schema_cache",
        eve_auth_manager_settings=get_auth_manager_settings(
            application_directory=application_directory / "eve_auth_manager"
        ),
    )
    # Ensure that the application directories exist.
    settings.application_directory.mkdir(parents=True, exist_ok=True)
    settings.logging_directory.mkdir(parents=True, exist_ok=True)
    settings.schema_cache_directory.mkdir(parents=True, exist_ok=True)
    return settings
