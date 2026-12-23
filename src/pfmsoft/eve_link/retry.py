"""Shared backoff policy for retryable ESI requests."""

import random


def retry_delay(attempt: int) -> float:
    """Return a randomized delay after the zero-based failed attempt."""
    return random.uniform(0.5, 1.0) if attempt == 0 else random.uniform(1.0, 2.0)
