"""Public facade and job boundary for the eve-link rewrite."""

import asyncio
from collections.abc import AsyncIterable, AsyncIterator, Iterable, Mapping
from copy import deepcopy
from types import TracebackType
from typing import Any, Self

import msgspec

from pfmsoft.eve_link.configuration import EveLinkSettings
from pfmsoft.eve_link.errors import EveLinkJobError
from pfmsoft.eve_link.models import (
    EsiError,
    EsiFailure,
    EsiRequest,
    EsiResult,
    EsiSuccess,
)
from pfmsoft.eve_link.progress import ProgressSnapshot
from pfmsoft.eve_link.protocols import (
    AuthBackend,
    CacheBackend,
    HttpRequest,
    HttpTransport,
)

_END = object()


class EveLinkJob:
    """One running or completed public rewrite job."""

    def __init__(
        self,
        *,
        loop: asyncio.AbstractEventLoop,
        task: asyncio.Task[None] | None,
        queue: asyncio.Queue[object],
    ) -> None:
        """Initialize a job with one undelivered-result queue."""
        self._loop = loop
        self._task = task
        self._queue = queue
        self._stream_consumers = 0
        self._closed = False
        self._progress = ProgressSnapshot()
        self.error: EsiError | None = None

    @property
    def progress(self) -> ProgressSnapshot:
        """Return the latest progress snapshot."""
        return self._progress

    async def cancel(self) -> None:
        """Request cancellation and wait for job cleanup."""
        if self._task is not None:
            self._task.cancel()
            await asyncio.gather(self._task, return_exceptions=True)

    async def close(self) -> None:
        """Cancel and close the job, discarding any remaining queued results."""
        await self.cancel()
        self._closed = True

    async def results(self) -> AsyncIterator[EsiResult]:
        """Yield each undelivered result once."""
        if self._closed:
            raise RuntimeError("Job is closed")
        if self._stream_consumers:
            raise RuntimeError("Job already has an active result consumer")
        self._stream_consumers += 1
        try:
            while True:
                item = await self._queue.get()
                if item is _END:
                    if self.error is not None:
                        raise EveLinkJobError(self.error)
                    return
                if isinstance(item, EsiError):
                    self.error = item
                    continue
                yield item
        finally:
            self._stream_consumers -= 1

    async def __aenter__(self) -> Self:
        """Enter the job context."""
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Close the job when leaving its context."""
        await self.close()


class EveLink:
    """Public rewrite facade bound to one event loop."""

    def __init__(
        self,
        *,
        settings: EveLinkSettings,
        transport: HttpTransport,
        cache: CacheBackend | None = None,
        auth: AuthBackend | None = None,
        transport_owned: bool = False,
        cache_owned: bool = False,
    ) -> None:
        """Create a settings snapshot and bind replaceable backends."""
        self.settings = deepcopy(settings)
        self._transport = transport
        self._cache = cache
        self._auth = auth
        self._transport_owned = transport_owned
        self._cache_owned = cache_owned
        self._loop: asyncio.AbstractEventLoop | None = None
        self._closed = False
        self._jobs: set[EveLinkJob] = set()

    def _bind_loop(self) -> asyncio.AbstractEventLoop:
        if self._closed:
            raise RuntimeError("EveLink facade is closed")
        loop = asyncio.get_running_loop()
        if self._loop is None:
            self._loop = loop
        elif self._loop is not loop:
            raise RuntimeError("EveLink facade is bound to another event loop")
        return loop

    def run(
        self,
        input_value: (
            EsiRequest
            | Mapping[str, Any]
            | Iterable[EsiRequest | Mapping[str, Any]]
            | AsyncIterable[EsiRequest | Mapping[str, Any]]
        ),
    ) -> EveLinkJob:
        """Start one single or streamed collection execution job."""
        loop = self._bind_loop()
        queue: asyncio.Queue[object] = asyncio.Queue()
        job = EveLinkJob(loop=loop, task=None, queue=queue)
        task = loop.create_task(self._run_job(input_value, queue, job))
        job._task = task
        self._jobs.add(job)
        return job

    async def _run_job(
        self,
        input_value: object,
        queue: asyncio.Queue[object],
        job: EveLinkJob,
    ) -> None:
        accepted = 0
        completed = 0
        try:
            if isinstance(input_value, (EsiRequest, Mapping)):
                source = (input_value,)
            elif isinstance(input_value, AsyncIterable):
                source = input_value
            else:
                source = iter(input_value)

            if isinstance(source, AsyncIterable):
                iterator: AsyncIterator[object] = source.__aiter__()
                async for submitted in iterator:
                    input_index = accepted
                    accepted += 1
                    result = await self._execute_one(submitted, input_index)
                    await queue.put(result)
                    completed += 1
                    job._progress = ProgressSnapshot(
                        accepted=accepted, completed=completed
                    )
            else:
                for submitted in source:
                    input_index = accepted
                    accepted += 1
                    result = await self._execute_one(submitted, input_index)
                    await queue.put(result)
                    completed += 1
                    job._progress = ProgressSnapshot(
                        accepted=accepted, completed=completed
                    )
        except asyncio.CancelledError:
            return
        except Exception as error:
            job_error = EsiError(
                code="job_error",
                message=str(error) or error.__class__.__name__,
            )
            await queue.put(job_error)
        finally:
            await queue.put(_END)

    async def _execute_one(self, submitted: object, input_index: int) -> EsiResult:
        try:
            if isinstance(submitted, EsiRequest):
                request = submitted
            elif isinstance(submitted, Mapping):
                request = msgspec.convert(submitted, type=EsiRequest)
            else:
                raise msgspec.ValidationError(
                    "submitted request must be a request or mapping"
                )
        except msgspec.ValidationError as error:
            return EsiResult(
                input_index=input_index,
                request=None,
                result=EsiFailure(
                    error=EsiError(code="invalid_request", message=str(error))
                ),
            )

        operation_id = request.operation_id
        http_request = HttpRequest(
            method="GET",
            url=f"https://esi.evetech.net/latest/{operation_id}",
        )
        try:
            response = await self._transport.send(http_request)
        except Exception as error:
            return EsiResult(
                input_index=input_index,
                request=msgspec.to_builtins(request),
                result=EsiFailure(
                    error=EsiError(
                        code="http_error",
                        message=str(error) or error.__class__.__name__,
                        http_status=None,
                    )
                ),
            )

        return EsiResult(
            input_index=input_index,
            request=msgspec.to_builtins(request),
            result=EsiSuccess(
                data=response.data,
                http_status=response.status,
                received_at=None,
                expires_at=None,
                cache_status="not-cacheable",
            ),
        )

    async def close(self) -> None:
        """Close active jobs and resources owned by this facade."""
        if self._closed:
            return
        self._closed = True
        await asyncio.gather(*(job.close() for job in self._jobs))
        if self._transport_owned:
            await self._transport.close()
        if self._cache_owned and self._cache is not None:
            close_method = getattr(self._cache, "close", None)
            if callable(close_method):
                await close_method()

    async def __aenter__(self) -> Self:
        """Enter the facade context."""
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Close facade-owned resources."""
        await self.close()
