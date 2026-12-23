"""Shared settings constructors for eve-link tests."""

from pathlib import Path

from pfmsoft.eve_auth_manager.settings import get_settings as get_auth_settings
from pfmsoft.eve_sd.settings import get_settings as get_sd_settings

from pfmsoft.eve_link.settings import EveLinkSettings


def make_settings(
    *,
    application_directory: Path,
    max_in_flight: int = 10,
    starts_per_minute: int = 600,
    log_level: str = "INFO",
) -> EveLinkSettings:
    """Build one explicit resolved snapshot rooted in an isolated test directory."""
    return EveLinkSettings(
        application_directory=application_directory,
        logging_directory=application_directory / "logs",
        max_in_flight=max_in_flight,
        starts_per_minute=starts_per_minute,
        log_level=log_level,
        eve_auth_settings=get_auth_settings(
            application_directory / "eve_auth_manager",
            load_config=False,
        ),
        eve_sd_settings=get_sd_settings(application_directory / "eve_sd"),
    )
