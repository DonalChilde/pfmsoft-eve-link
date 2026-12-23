"""Cancellation-safe execution of blocking backend calls."""

import asyncio
from collections.abc import Callable


class BlockingOperationCancelled(asyncio.CancelledError):
    """Report a blocking operation that failed while cancellation waited for it."""

    def __init__(self, operation: str, error_type: str) -> None:
        """Describe the failed operation without exposing backend error text."""
        super().__init__(f"{operation} failed during cancellation ({error_type})")


async def run_blocking[**P, T](
    description: str,
    operation: Callable[P, T],
    /,
    *args: P.args,
    **kwargs: P.kwargs,
) -> T:
    """Wait for a started worker even if its caller is repeatedly cancelled."""
    task = asyncio.create_task(asyncio.to_thread(operation, *args, **kwargs))
    try:
        return await asyncio.shield(task)
    except asyncio.CancelledError:
        while not task.done():
            try:
                await asyncio.shield(task)
            except asyncio.CancelledError:
                continue
            except Exception:  # noqa: BLE001
                break
        if not task.cancelled():
            try:
                task.result()
            except Exception as error:  # noqa: BLE001
                raise BlockingOperationCancelled(
                    description, type(error).__name__
                ) from None
        raise
