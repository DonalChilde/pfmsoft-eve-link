"""Typed rewrite API errors."""

from pfmsoft.eve_link.models import EsiError


class EveLinkError(RuntimeError):
    """Base exception for eve-link rewrite API failures."""


class EveLinkJobError(EveLinkError):
    """Invocation-level failure raised after a job yields completed results."""

    def __init__(self, error: EsiError) -> None:
        """Initialize the exception with the structured invocation error."""
        super().__init__(error.message)
        self.error = error
