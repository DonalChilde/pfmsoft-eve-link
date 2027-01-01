"""Public facade and job boundary for eve-link."""

import asyncio
import inspect
import logging
import uuid
from collections.abc import (
    AsyncIterable,
    AsyncIterator,
    Awaitable,
    Callable,
    Iterable,
    Mapping,
    Sized,
)
from contextlib import AsyncExitStack
from copy import deepcopy
from datetime import datetime, timedelta
from time import monotonic
from types import TracebackType
from typing import Any, Protocol, Self, cast

import msgspec
from whenever import Instant

from pfmsoft.eve_link._timestamps import as_instant, receipt_instant
from pfmsoft.eve_link.blocking import BlockingOperationCancelled
from pfmsoft.eve_link.errors import EveLinkError, EveLinkJobError
from pfmsoft.eve_link.http import (
    CacheBackendError,
    CachedHttpResponse,
    CacheInvalidationError,
    HttpBackendError,
    evaluate_http_cache_policy,
    merge_revalidation_headers,
    retry_after_detail,
    unsupported_vary,
)
from pfmsoft.eve_link.models import (
    CacheCheckStatus,
    EsiAuthorization,
    EsiCacheStatus,
    EsiDetails,
    EsiError,
    EsiFailure,
    EsiInvalid,
    EsiRequest,
    EsiResult,
    EsiSuccess,
    EsiValid,
    EsiWarning,
)
from pfmsoft.eve_link.pagination import (
    PaginationError,
    PaginationRateLimit,
    XPagesCollector,
)
from pfmsoft.eve_link.progress import PageProgress, ProgressSnapshot
from pfmsoft.eve_link.protocols import (
    AuthBackend,
    CacheBackend,
    FencedCacheBackend,
    HttpRequest,
    HttpResponse,
    HttpTransport,
    IdentifiedAuthBackend,
    ManagedPaginationBackend,
    PageSender,
    PaginationBackend,
    ProgressPaginationBackend,
    RateLimitBackend,
)
from pfmsoft.eve_link.rate_limit import (
    GLOBAL_ERROR_LIMIT_BUCKET,
    RateLimitCapacityError,
    RateLimitOperationError,
    RateLimitReconciliation,
)
from pfmsoft.eve_link.redaction import redact_server_error
from pfmsoft.eve_link.request_decoding import (
    DecodedRequest,
    InvalidRequestRecord,
    sanitize_submitted,
)
from pfmsoft.eve_link.request_runtime import build_runtime_http_request, target_uri
from pfmsoft.eve_link.retry import retry_delay
from pfmsoft.eve_link.schema.operation_index import (
    OperationIndex,
    RateLimitMetadata,
    SchemaIndexError,
)
from pfmsoft.eve_link.schema.request_parameters import validate_request_parameters
from pfmsoft.eve_link.schema_provider import SchemaCacheEmptyError, SchemaProvider
from pfmsoft.eve_link.schema_selection import (
    SchemaSelection,
    SchemaSelectionError,
    validate_compatibility_date,
)
from pfmsoft.eve_link.settings import EveLinkSettings

_END = object()
_LOGGER = logging.getLogger(__name__)
_SENSITIVE_RESPONSE_HEADERS = frozenset(
    {"authorization", "proxy-authorization", "cookie", "set-cookie"}
)


class _InputSourceFailure(Exception):
    """Preserve a source exception while active requests finish."""


type RequestInput = (
    EsiRequest | Mapping[str, object] | DecodedRequest | InvalidRequestRecord
)
type RequestBatchInput = (
    RequestInput | Iterable[RequestInput] | AsyncIterable[RequestInput]
)


class _RequestProcessor(Protocol):
    """Process one validated request within a facade job."""

    async def __call__(
        self, submitted: RequestInput, input_index: int, *, job: EveLinkJob
    ) -> EsiResult: ...


class _ScheduledTransport:
    """Apply one facade scheduler to schema and metadata transport sends."""

    def __init__(
        self,
        *,
        send: Callable[[HttpRequest], Awaitable[HttpResponse]],
    ) -> None:
        self._send = send

    async def send(self, request: HttpRequest) -> HttpResponse:
        return await self._send(request)

    async def close(self) -> None:
        return None


def _known_input_total(input_value: object) -> int | None:
    if isinstance(
        input_value, (EsiRequest, Mapping, DecodedRequest, InvalidRequestRecord)
    ):
        return 1
    if isinstance(input_value, Sized):
        return len(input_value)
    if isinstance(input_value, AsyncIterable):
        return None
    return None


def _raise_if_cancelling() -> None:
    task = asyncio.current_task()
    if task is not None and task.cancelling():
        raise asyncio.CancelledError


def _response_token_cost(status: int) -> int:
    if status >= 500 or status == 429:
        return 0
    if 400 <= status < 500:
        return 5
    if 300 <= status < 400:
        return 1
    return 2


def _header_integer(headers: dict[str, str], *, name: str) -> int | None:
    value = next(
        (value for header, value in headers.items() if header.casefold() == name),
        None,
    )
    if value is None or not value.isascii() or not value.isdecimal():
        return None
    return int(value)


def _response_rate_limit(
    response: HttpResponse,
) -> tuple[str, int, timedelta] | None:
    headers = {name.casefold(): value for name, value in response.headers.items()}
    group = headers.get("x-ratelimit-group")
    limit = headers.get("x-ratelimit-limit")
    if group is None or not group.strip() or limit is None:
        return None
    max_text, separator, window_size = limit.partition("/")
    max_tokens = _header_integer({"value": max_text}, name="value")
    if not separator or max_tokens is None or max_tokens <= 0:
        return None
    try:
        window = RateLimitMetadata(
            group=group,
            max_tokens=max_tokens,
            window_size=window_size,
        ).window_duration
    except SchemaIndexError:
        return None
    return group, max_tokens, window


def _bucket_identity(bucket: str) -> str:
    if bucket.startswith("esi:group:"):
        scoped = bucket.removeprefix("esi:group:")
        if scoped.endswith(":public"):
            return "public"
        marker = ":credential:"
        if marker in bucket:
            return "credential:" + bucket.split(marker, 1)[1]
        prefix, separator, character_id = scoped.rpartition(":character:")
        return f"character:{character_id}" if separator and prefix else "public"
    if bucket.startswith("esi:credential:"):
        return ":".join(bucket.split(":")[1:-1])
    if bucket.startswith("esi:character:"):
        scoped = bucket.removeprefix("esi:character:")
        character_id, separator, _operation = scoped.partition(":")
        return f"character:{character_id}" if separator else "public"
    return "public"


def _request_identity(
    authorization: EsiAuthorization | msgspec.UnsetType,
    credential_id: str | None,
) -> str:
    """Build the stable identity used to partition protected runtime state."""
    match authorization:
        case EsiAuthorization(character_id=character_id) if credential_id is not None:
            return f"credential:{credential_id}:character:{character_id}"
        case EsiAuthorization(character_id=character_id):
            return f"character:{character_id}"
        case _:
            return "public"


def _execution_error_code(error: Exception) -> str:
    """Classify owned/backend exceptions into the public error-code set."""
    match error:
        case CacheBackendError():
            return "cache_error"
        case RateLimitOperationError():
            return "rate_limit_error"
        case HttpBackendError(http_status=420 | 429):
            return "rate_limit_error"
        case PaginationError():
            return "pagination_error"
        case _:
            return "http_error"


def _response_detail_headers(response: HttpResponse) -> dict[str, str]:
    """Return response headers safe for detailed, secret-free output."""
    return {
        name: value
        for name, value in response.headers.items()
        if name.casefold() not in _SENSITIVE_RESPONSE_HEADERS
    }


def _reservation_deadline(reservations: tuple[object, ...]) -> Instant | None:
    deadlines = [
        as_instant(deadline)
        for reservation in reservations
        if isinstance(
            deadline := getattr(reservation, "deadline", None),
            (Instant, datetime, str),
        )
    ]
    return min(deadlines) if deadlines else None


def _cancelled_request(submitted: object) -> dict[str, object] | None:
    if isinstance(submitted, (DecodedRequest, InvalidRequestRecord)):
        if submitted.submitted is None:
            return None
        value = submitted.submitted
    elif isinstance(submitted, EsiRequest):
        value = msgspec.to_builtins(submitted)
    elif isinstance(submitted, Mapping):
        mapping = cast(Mapping[object, object], submitted)
        if not all(isinstance(key, str) for key in mapping):
            return None
        value = dict(cast(Mapping[str, object], mapping))
    else:
        return None
    headers = value.get("header_parameters")
    if headers is not None and not isinstance(headers, dict):
        return None
    if isinstance(headers, dict):
        header_mapping = cast(dict[object, object], headers)
        if not all(isinstance(key, str) for key in header_mapping):
            return None
    return sanitize_submitted(value)


class EveLinkOwnerProtocol(Protocol):
    """Owner operations required by EveLinkSchema."""

    def bind_loop(self) -> asyncio.AbstractEventLoop:
        """Bind or verify the owning facade event loop."""
        ...

    @property
    def schema_provider(self) -> SchemaProvider | None:
        """Return the configured schema provider."""
        ...

    @property
    def schema_selection(self) -> SchemaSelection | None:
        """Return the current schema selection."""
        ...

    def discard_schema_selection(self) -> None:
        """Clear initialized selection so it is rebuilt on next use."""
        ...

    async def refresh_schemas(self) -> tuple[str, ...]:
        """Refresh and rebuild schema selection."""
        ...

    async def initialize_schemas(self) -> SchemaSelection:
        """Initialize schema selection."""
        ...


class EveLinkSchema:
    """Schema discovery and export operations owned by a facade."""

    def __init__(self, eve_link: EveLinkOwnerProtocol) -> None:
        """Bind schema operations to their owning facade."""
        self._eve_link = eve_link

    async def list(self) -> tuple[str, ...]:
        """List cached compatibility dates."""
        eve_link = self._eve_link
        eve_link.bind_loop()
        if eve_link.schema_provider is not None:
            entries = eve_link.schema_provider.manager.list_entries()
            return tuple(entry.compatibility_date for entry in entries)
        if eve_link.schema_selection is not None:
            return eve_link.schema_selection.available_dates
        raise RuntimeError("No schema provider or selection is configured")

    async def check(self) -> bool:
        """Return whether at least one usable cached schema exists."""
        return bool(await self.list())

    async def refresh(self) -> SchemaSelection:
        """Refresh advertised dates and rebuild pinned selection."""
        eve_link = self._eve_link
        if eve_link.schema_provider is not None:
            await eve_link.refresh_schemas()
        selection = await eve_link.initialize_schemas()
        return selection

    async def clear(
        self,
        *,
        compatibility_date: str | None = None,
        all_dates: bool = False,
    ) -> int:
        """Clear one compatibility date or all cached schemas."""
        eve_link = self._eve_link
        eve_link.bind_loop()
        if eve_link.schema_provider is None:
            raise RuntimeError("No schema provider is configured")
        if (compatibility_date is not None) == all_dates:
            raise ValueError("Provide exactly one of compatibility_date or all_dates")
        manager = eve_link.schema_provider.manager
        if all_dates:
            deleted = manager.clear_all()
        else:
            if compatibility_date is None:
                raise ValueError("A compatibility date is required")
            deleted = manager.clear_date(compatibility_date=compatibility_date)
        eve_link.discard_schema_selection()
        return deleted

    async def export(
        self,
        *,
        compatibility_date: str | None = None,
        output_format: str = "raw",
    ) -> dict[str, object]:
        """Resolve and return one schema export object."""
        eve_link = self._eve_link
        eve_link.bind_loop()
        if eve_link.schema_provider is None:
            raise RuntimeError("No schema provider is configured")
        selection = await eve_link.initialize_schemas()
        try:
            index = selection.select(compatibility_date)
        except SchemaSelectionError as error:
            raise ValueError(str(error)) from error
        if output_format not in {"raw", "dereferenced", "both"}:
            raise ValueError("output_format must be raw, dereferenced, or both")
        cached_schema = eve_link.schema_provider.manager.load(
            compatibility_date=index.compatibility_date
        )
        if cached_schema.raw_schema is None and output_format in {"raw", "both"}:
            raise ValueError(
                "Cached schema predates raw-document preservation; refresh it first"
            )
        result: dict[str, object] = {
            "compatibility_date": index.compatibility_date,
            "format": output_format,
        }
        if output_format in {"raw", "both"}:
            result["raw"] = cached_schema.raw_schema
        if output_format in {"dereferenced", "both"}:
            result["dereferenced"] = cached_schema.dereferenced_schema
        return result

    async def doc(
        self,
        *,
        compatibility_date: str | None = None,
    ) -> str:
        """Generate Markdown documentation for a selected cached schema."""
        eve_link = self._eve_link
        eve_link.bind_loop()
        if eve_link.schema_provider is None:
            raise RuntimeError("No schema provider is configured")
        selection = await eve_link.initialize_schemas()
        try:
            index = selection.select(compatibility_date)
        except SchemaSelectionError as error:
            raise ValueError(str(error)) from error
        from pfmsoft.eve_link.schema.models import EsiSchema

        def thaw(value: object) -> object:
            if isinstance(value, dict):
                mapping = cast(dict[object, object], value)
                return {str(key): thaw(item) for key, item in mapping.items()}
            if isinstance(value, Mapping):
                mapping = cast(Mapping[object, object], value)
                return {str(key): thaw(item) for key, item in mapping.items()}
            if isinstance(value, tuple):
                return [thaw(item) for item in cast(tuple[object, ...], value)]
            return value

        dereferenced = thaw(dict(index.schema_document))
        if not isinstance(dereferenced, dict):
            raise TypeError("Schema document could not be converted for documentation")
        dereferenced_object = cast(dict[object, object], dereferenced)
        if not all(isinstance(key, str) for key in dereferenced_object):
            raise TypeError("Schema document keys must be strings")
        schema = EsiSchema(
            dereferenced_schema=cast(dict[str, Any], dereferenced_object)
        )
        from pfmsoft.eve_link.schema.schema_report import (
            generate_esi_schema_markdown_report,
        )

        return generate_esi_schema_markdown_report(schema=schema)

    async def changelog(self) -> object:
        """Return the changelog published with the cached schema set."""
        eve_link = self._eve_link
        eve_link.bind_loop()
        if eve_link.schema_provider is None:
            raise RuntimeError("No schema provider is configured")
        try:
            return eve_link.schema_provider.manager.load_changelog()
        except Exception as error:
            raise EveLinkError(
                f"Unable to load cached schema changelog: {error}"
            ) from error


class EveLinkCache:
    """Read-only cache inspection operations owned by a facade."""

    def __init__(self, eve_link: EveLink) -> None:
        """Bind cache inspection to its owning facade."""
        self._eve_link = eve_link

    def check(self, input_value: RequestBatchInput) -> EveLinkJob:
        """Check one or more requests without fetching or mutating responses."""
        return self._eve_link.cache_check(input_value)


class EveLinkJob:
    """One running or completed public EveLink job.

    Consume `results()` inside an async context manager. Results have one active
    consumer and are not replayed. `progress` exposes logical request counts and
    optional page counts; `error` records invocation-level failure.
    """

    def __init__(
        self,
        *,
        loop: asyncio.AbstractEventLoop,
        task: asyncio.Task[None] | None,
        queue: asyncio.Queue[object],
        total: int | None = None,
        details: bool = False,
    ) -> None:
        """Initialize a job with one undelivered-result queue."""
        self._loop = loop
        self.task = task
        self._queue = queue
        self._result_slots = asyncio.Semaphore(queue.maxsize - 2)
        self._terminal_enqueued = False
        self._terminal_consumed = False
        self._stream_consumers = 0
        self.closed = False
        self.progress_state = ProgressSnapshot(total=total)
        self.include_details = details
        self._started_at = monotonic()
        self._finished_at: float | None = None
        self.rate_limit_wait_seconds = 0.0
        self.error: EsiError | None = None
        self.warning_420_seen = False
        self.warning_429_seen = False
        self._outcome_unknown = False
        self.request_outcomes: dict[asyncio.Task[object], bool] = {}
        self.pending_results: dict[asyncio.Task[EsiResult], EsiResult] = {}
        self.latest_schema_index: OperationIndex | None = None

    @property
    def progress(self) -> ProgressSnapshot:
        """Return the latest progress snapshot."""
        end = self._finished_at if self._finished_at is not None else monotonic()
        return msgspec.structs.replace(
            self.progress_state,
            elapsed_seconds=end - self._started_at,
            cumulative_rate_limit_wait_seconds=self.rate_limit_wait_seconds,
        )

    def set_request_outcome(
        self, value: bool, *, task: asyncio.Task[object] | None = None
    ) -> None:
        """Record whether a task may have sent a state-changing request."""
        current = task if task is not None else asyncio.current_task()
        self._outcome_unknown = value
        if current is not None:
            self.request_outcomes[current] = value

    def request_outcome(self, *, task: asyncio.Task[object] | None = None) -> bool:
        """Return the task's latest request outcome state."""
        current = task if task is not None else asyncio.current_task()
        if current is not None:
            return self.request_outcomes.get(current, self._outcome_unknown)
        return self._outcome_unknown

    async def cancel(self) -> None:
        """Request cancellation and wait for cleanup without discarding results.

        Continue consuming `results()` to receive completed and cancellation
        results. If the caller is cancelled, job cleanup still finishes before
        `CancelledError` propagates, including with repeated caller cancellation.
        """
        if self.task is not None:
            if not self.task.done() and not self.task.cancelling():
                self.task.cancel()
            cleanup = asyncio.gather(self.task, return_exceptions=True)
            try:
                await asyncio.shield(cleanup)
            except asyncio.CancelledError:
                while not cleanup.done():
                    try:
                        await asyncio.shield(cleanup)
                    except asyncio.CancelledError:
                        continue
                raise

    async def publish(self, result: EsiResult) -> None:
        """Publish one completed result unless the job is closed."""
        if self.closed:
            return
        await self._result_slots.acquire()
        if self.closed:
            self._result_slots.release()
            return
        self._queue.put_nowait(result)

    def finish(self) -> None:
        """Publish the terminal marker exactly once."""
        if not self._terminal_enqueued:
            self._finished_at = monotonic()
            if self.error is not None:
                state = "failed"
            elif self.task is not None and self.task.cancelling():
                state = "cancelled"
            else:
                state = "completed"
            total = (
                self.progress_state.accepted
                if state == "completed"
                else self.progress_state.total
            )
            self.progress_state = msgspec.structs.replace(
                self.progress_state, state=state, total=total
            )
            self._terminal_enqueued = True
            self._queue.put_nowait(_END)

    async def close(self) -> None:
        """Cancel and close the job; closing explicitly discards queued results."""
        self.closed = True
        try:
            await self.cancel()
        finally:
            while not self._queue.empty():
                try:
                    self._queue.get_nowait()
                except asyncio.QueueEmpty:
                    break
            if self._stream_consumers:
                self._queue.put_nowait(_END)

    async def results(self) -> AsyncIterator[EsiResult]:
        """Yield each undelivered result once in publication order.

        Execution results may arrive out of input order; correlate them using
        `input_index` and the sanitized submitted request. A later consumer can
        resume undelivered results after this iterator is closed.

        Raises:
            RuntimeError: If the job is closed or another consumer is active.
            EveLinkJobError: After queued results when an invocation-level error
                terminated the job. Individual request failures are results.
        """
        if self.closed:
            raise RuntimeError("Job is closed")
        if self._stream_consumers:
            raise RuntimeError("Job already has an active result consumer")
        self._stream_consumers += 1
        try:
            if self._terminal_consumed:
                if self.error is not None:
                    raise EveLinkJobError(self.error)
                return
            while True:
                item = await self._queue.get()
                if self.closed:
                    return
                if item is _END:
                    self._terminal_consumed = True
                    if self.error is not None:
                        raise EveLinkJobError(self.error)
                    return
                if isinstance(item, EsiError):
                    self.error = item
                    continue
                if not isinstance(item, EsiResult):
                    raise TypeError("Job queue contained an invalid result")
                self._result_slots.release()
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
    """Public EveLink facade bound to one event loop.

    A configured cache must implement FencedCacheBackend for state-changing
    requests, so successful mutations can invalidate cached target variants.
    """

    def __init__(
        self,
        *,
        settings: EveLinkSettings,
        transport: HttpTransport,
        cache: CacheBackend | None = None,
        auth: AuthBackend | None = None,
        paginator: PaginationBackend | None = None,
        rate_limit: RateLimitBackend | None = None,
        schema_index: OperationIndex | None = None,
        schema_selection: SchemaSelection | None = None,
        schema_provider: SchemaProvider | None = None,
        result_queue_size: int = 64,
        transport_owned: bool = False,
        cache_owned: bool = False,
    ) -> None:
        """Copy settings and bind replaceable backends without starting a job.

        Injected backends remain caller-owned unless `transport_owned` or
        `cache_owned` is enabled. Use `create_eve_link()` for standard composition.
        `result_queue_size` bounds queued undelivered results and must be positive.
        """
        self.settings = deepcopy(settings)
        self._transport = transport
        self._cache = cache
        self._auth = auth
        self._paginator = paginator
        self._rate_limit = rate_limit
        self._schema_index = schema_index
        self._schema_selection = schema_selection
        self._schema_provider = schema_provider
        self._schema_init_task: asyncio.Task[SchemaSelection] | None = None
        self._schema_init_waiters = 0
        self._transport_owned = transport_owned
        self._cache_owned = cache_owned
        self._owned_resource_stack: AsyncExitStack | None = None
        if type(result_queue_size) is not int or result_queue_size <= 0:
            raise ValueError("result_queue_size must be a positive integer")
        self._result_queue_size = result_queue_size
        self._loop: asyncio.AbstractEventLoop | None = None
        self._closed = False
        self._close_task: asyncio.Task[None] | None = None
        self._jobs: set[EveLinkJob] = set()
        self._request_slots = asyncio.Semaphore(settings.max_in_flight)
        self._start_lock = asyncio.Lock()
        self._next_start_at = monotonic()
        self._start_interval = 60.0 / settings.starts_per_minute
        self._schema_transport = _ScheduledTransport(
            send=self._send_schema_request,
        )
        self.schema = EveLinkSchema(self)
        self.cache = EveLinkCache(self)

    def _bind_loop(self) -> asyncio.AbstractEventLoop:
        if self._closed:
            raise RuntimeError("EveLink facade is closed")
        loop = asyncio.get_running_loop()
        if self._loop is None:
            self._loop = loop
        elif self._loop is not loop:
            raise RuntimeError("EveLink facade is bound to another event loop")
        return loop

    def bind_loop(self) -> asyncio.AbstractEventLoop:
        """Bind or verify the facade event loop for owned operation groups."""
        return self._bind_loop()

    def _adopt_owned_resources(self, resources: AsyncExitStack) -> None:
        """Transfer a factory's rollback stack to the facade."""
        if self._owned_resource_stack is not None:
            raise RuntimeError("EveLink already owns a resource stack")
        self._owned_resource_stack = resources

    @property
    def schema_provider(self) -> SchemaProvider | None:
        """Return the configured schema provider."""
        return self._schema_provider

    @property
    def schema_selection(self) -> SchemaSelection | None:
        """Return the initialized schema selection."""
        return self._schema_selection

    def discard_schema_selection(self) -> None:
        """Clear initialized selection so it is rebuilt when requested."""
        self._schema_selection = None

    async def initialize_schemas(self) -> SchemaSelection:
        """Share first-use initialization among concurrent callers."""
        loop = self._bind_loop()
        while True:
            if self._closed:
                raise RuntimeError("EveLink facade is closed")
            if self._schema_selection is not None:
                return self._schema_selection
            if self._schema_provider is None:
                raise RuntimeError("No schema provider is configured")
            task = self._schema_init_task
            if task is not None and task.cancelling():
                await asyncio.shield(asyncio.gather(task, return_exceptions=True))
                continue
            if task is None:
                task = loop.create_task(self._initialize_schemas_once())
                self._schema_init_task = task
                task.add_done_callback(self._schema_initialization_done)
            self._schema_init_waiters += 1
            try:
                return await asyncio.shield(task)
            finally:
                self._schema_init_waiters -= 1
                if self._schema_init_waiters == 0:
                    if not task.done():
                        task.cancel()
                        await asyncio.shield(
                            asyncio.gather(task, return_exceptions=True)
                        )
                    if self._schema_init_task is task and task.done():
                        self._schema_init_task = None

    def _schema_initialization_done(self, task: asyncio.Task[SchemaSelection]) -> None:
        if self._schema_init_task is task and self._schema_init_waiters == 0:
            self._schema_init_task = None
            if not task.cancelled():
                task.exception()

    async def _initialize_schemas_once(self) -> SchemaSelection:
        provider = self._schema_provider
        if provider is None:
            raise RuntimeError("No schema provider is configured")
        try:
            selection = await provider.initialize()
        except SchemaCacheEmptyError:
            _raise_if_cancelling()
            await provider.refresh(self._schema_transport)
            _raise_if_cancelling()
            selection = await provider.initialize()
        _raise_if_cancelling()
        if self._schema_selection is not None:
            return self._schema_selection
        self._schema_selection = selection
        return selection

    async def refresh_schemas(self) -> tuple[str, ...]:
        """Refresh advertised compatibility dates and missing schemas."""
        if self._closed:
            raise RuntimeError("EveLink facade is closed")
        self._bind_loop()
        if self._schema_provider is None:
            raise RuntimeError("No schema provider is configured")
        dates = await self._schema_provider.refresh(self._schema_transport)
        self._schema_selection = await self._schema_provider.initialize()
        return dates

    def run(
        self, input_value: RequestBatchInput, *, details: bool = False
    ) -> EveLinkJob:
        """Start an execution job on the current running event loop.

        Args:
            input_value: One request or mapping, or a synchronous/asynchronous
                iterable of decoded request records. Raw JSON text is not accepted.
            details: Include logical timing and response details in successes.

        Returns:
            A job yielding correlated results in completion order. Consume it
            inside an async context manager so early exit closes accepted work.

        Raises:
            RuntimeError: If closed, outside a running loop, or bound to another
                event loop.
        """
        loop = self._bind_loop()
        # Reserve space for one in-flight result and the terminal marker on cancel.
        queue: asyncio.Queue[object] = asyncio.Queue(
            maxsize=self._result_queue_size + 2
        )
        job = EveLinkJob(
            loop=loop,
            task=None,
            queue=queue,
            total=_known_input_total(input_value),
            details=details,
        )
        task = loop.create_task(self._run_job(input_value, queue, job))
        job.task = task
        task.add_done_callback(lambda _: self._finish_job(job))
        self._jobs.add(job)
        return job

    def validate(self, input_value: RequestBatchInput) -> EveLinkJob:
        """Start a validation-only job without sending ESI operation requests.

        Accepts the same decoded input forms as `run`. Requires a supplied schema
        index or selection, or a configured schema provider. An empty provider
        cache may trigger metadata fetches; validation does not read the response
        cache or acquire access tokens. Results contain `EsiValid`, `EsiInvalid`,
        or failures. Consume the returned job inside an async context manager.
        """
        loop = self._bind_loop()
        queue: asyncio.Queue[object] = asyncio.Queue(
            maxsize=self._result_queue_size + 2
        )
        job = EveLinkJob(
            loop=loop, task=None, queue=queue, total=_known_input_total(input_value)
        )
        task = loop.create_task(self._validate_job(input_value, queue, job))
        job.task = task
        task.add_done_callback(lambda _: self._finish_job(job))
        self._jobs.add(job)
        return job

    def cache_check(self, input_value: RequestBatchInput) -> EveLinkJob:
        """Start a read-only cache-status job for the same input forms as `run`.

        Validate requests and inspect logical cache entries without fetching ESI
        responses or refreshing tokens. Authenticated checks may read local
        authorization storage. Consume the returned job in an async context.
        """
        loop = self._bind_loop()
        queue: asyncio.Queue[object] = asyncio.Queue(
            maxsize=self._result_queue_size + 2
        )
        job = EveLinkJob(
            loop=loop, task=None, queue=queue, total=_known_input_total(input_value)
        )
        task = loop.create_task(self._cache_check_job(input_value, queue, job))
        job.task = task
        task.add_done_callback(lambda _: self._finish_job(job))
        self._jobs.add(job)
        return job

    def _finish_job(self, job: EveLinkJob) -> None:
        job.finish()
        self._jobs.discard(job)

    async def _pin_job_schema(self, job: EveLinkJob) -> None:
        selection = self._schema_selection
        if selection is None and self._schema_provider is not None:
            selection = await self.initialize_schemas()
        if selection is not None:
            job.latest_schema_index = selection.select(None)
        else:
            job.latest_schema_index = self._schema_index

    def _select_request_schema(
        self, request: EsiRequest, *, job: EveLinkJob | None
    ) -> OperationIndex | None:
        compatibility_date = request.compatibility_date
        if (
            isinstance(compatibility_date, msgspec.UnsetType)
            or compatibility_date is None
            or compatibility_date == "latest"
        ):
            if job is not None:
                return job.latest_schema_index
            if self._schema_selection is not None:
                return self._schema_selection.select(None)
        elif self._schema_selection is not None:
            return self._schema_selection.select(compatibility_date)
        elif self._schema_index is not None:
            validate_compatibility_date(compatibility_date)
            if compatibility_date != self._schema_index.compatibility_date:
                raise SchemaSelectionError(
                    f"Compatibility date {compatibility_date} is unavailable"
                )
        return self._schema_index

    async def _validate_job(
        self,
        input_value: RequestBatchInput,
        queue: asyncio.Queue[object],
        job: EveLinkJob,
    ) -> None:
        await self._sequential_job(
            input_value, queue, job, processor=self._validate_one
        )

    async def _cache_check_job(
        self,
        input_value: RequestBatchInput,
        queue: asyncio.Queue[object],
        job: EveLinkJob,
    ) -> None:
        await self._sequential_job(
            input_value, queue, job, processor=self._cache_check_one
        )

    async def _sequential_job(
        self,
        input_value: RequestBatchInput,
        queue: asyncio.Queue[object],
        job: EveLinkJob,
        *,
        processor: _RequestProcessor,
    ) -> None:
        accepted = 0
        completed = 0
        failed = 0
        rate_limit_420_count = 0
        rate_limit_429_count = 0
        cumulative_wait = 0.0
        in_flight_request: object | None = None
        in_flight_index: int | None = None
        pending_result: EsiResult | None = None
        try:
            await self._pin_job_schema(job)
            if isinstance(
                input_value, (EsiRequest, Mapping, DecodedRequest, InvalidRequestRecord)
            ):
                source: Iterable[RequestInput] | AsyncIterable[RequestInput] = (
                    cast(RequestInput, input_value),
                )
            elif isinstance(input_value, AsyncIterable):
                source = input_value
            else:
                source = input_value

            if isinstance(source, AsyncIterable):
                iterator: AsyncIterator[RequestInput] = source.__aiter__()
                async for submitted in iterator:
                    input_index = accepted
                    accepted += 1
                    job.progress_state = msgspec.structs.replace(
                        job.progress_state, accepted=accepted
                    )
                    in_flight_request = submitted
                    in_flight_index = input_index
                    pending_result = await processor(submitted, input_index, job=job)
                    completed += 1
                    failed += isinstance(
                        pending_result.result, (EsiFailure, EsiInvalid)
                    )
                    job.progress_state = msgspec.structs.replace(
                        job.progress_state,
                        accepted=accepted,
                        completed=completed,
                        failed=failed,
                        rate_limit_420_count=rate_limit_420_count,
                        rate_limit_429_count=rate_limit_429_count,
                        cumulative_rate_limit_wait_seconds=cumulative_wait,
                    )
                    await job.publish(pending_result)
                    pending_result = None
                    in_flight_request = None
                    in_flight_index = None
            else:
                for submitted in source:
                    input_index = accepted
                    accepted += 1
                    job.progress_state = msgspec.structs.replace(
                        job.progress_state, accepted=accepted
                    )
                    in_flight_request = submitted
                    in_flight_index = input_index
                    pending_result = await processor(submitted, input_index, job=job)
                    completed += 1
                    failed += isinstance(
                        pending_result.result, (EsiFailure, EsiInvalid)
                    )
                    job.progress_state = msgspec.structs.replace(
                        job.progress_state,
                        accepted=accepted,
                        completed=completed,
                        failed=failed,
                        rate_limit_420_count=rate_limit_420_count,
                        rate_limit_429_count=rate_limit_429_count,
                        cumulative_rate_limit_wait_seconds=cumulative_wait,
                    )
                    await job.publish(pending_result)
                    pending_result = None
                    in_flight_request = None
                    in_flight_index = None
        except asyncio.CancelledError as error:
            if isinstance(error, BlockingOperationCancelled):
                job.error = EsiError(code="backend_error", message=str(error))
            cancelled = 0
            if pending_result is not None:
                queue.put_nowait(pending_result)
            elif in_flight_index is not None:
                queue.put_nowait(
                    EsiResult(
                        input_index=in_flight_index,
                        request=_cancelled_request(in_flight_request),
                        result=EsiFailure(
                            error=EsiError(code="cancelled", message="cancelled")
                        ),
                    )
                )
                completed += 1
                cancelled = 1
            job.progress_state = msgspec.structs.replace(
                job.progress_state,
                accepted=accepted,
                completed=completed,
                failed=failed,
                cancelled=cancelled,
            )
            return
        except Exception as error:  # noqa: BLE001
            job_error = EsiError(
                code="job_error",
                message=str(error) or error.__class__.__name__,
            )
            job.error = job_error
        finally:
            job.finish()

    async def _validate_one(
        self, submitted: RequestInput, input_index: int, job: EveLinkJob
    ) -> EsiResult:
        if isinstance(submitted, InvalidRequestRecord):
            return EsiResult(
                input_index=input_index,
                request=(
                    sanitize_submitted(submitted.submitted)
                    if submitted.submitted is not None
                    else None
                ),
                result=EsiInvalid(errors=[submitted.error]),
            )
        try:
            if isinstance(submitted, DecodedRequest):
                request = submitted.request
            elif isinstance(submitted, EsiRequest):
                request = submitted
            else:
                request = msgspec.convert(submitted, type=EsiRequest)
        except msgspec.ValidationError as error:
            return EsiResult(
                input_index=input_index,
                request=None,
                result=EsiInvalid(
                    errors=[EsiError(code="invalid_request", message=str(error))]
                ),
            )

        safe_request = sanitize_submitted(
            submitted.submitted
            if isinstance(submitted, DecodedRequest)
            else msgspec.to_builtins(request)
        )
        try:
            selected_index = self._select_request_schema(request, job=job)
        except SchemaSelectionError as error:
            return EsiResult(
                input_index=input_index,
                request=safe_request,
                result=EsiInvalid(
                    errors=[EsiError(code="schema_error", message=str(error))]
                ),
            )

        if selected_index is None:
            return EsiResult(
                input_index=input_index,
                request=safe_request,
                result=EsiInvalid(
                    errors=[
                        EsiError(
                            code="schema_error",
                            message="No schema index is configured",
                        )
                    ]
                ),
            )

        errors = validate_request_parameters(request, index=selected_index)
        return EsiResult(
            input_index=input_index,
            request=safe_request,
            result=EsiInvalid(errors=errors) if errors else EsiValid(),
        )

    async def _cache_check_one(
        self, submitted: RequestInput, input_index: int, job: EveLinkJob
    ) -> EsiResult:
        validation = await self._validate_one(submitted, input_index, job)
        if not isinstance(validation.result, EsiValid):
            return validation
        if isinstance(submitted, DecodedRequest):
            request = submitted.request
        elif isinstance(submitted, EsiRequest):
            request = submitted
        elif isinstance(submitted, Mapping):
            try:
                request = msgspec.convert(submitted, type=EsiRequest)
            except msgspec.ValidationError as error:
                return EsiResult(
                    input_index=input_index,
                    request=validation.request,
                    result=EsiInvalid(
                        errors=[EsiError(code="invalid_request", message=str(error))]
                    ),
                )
        else:
            return validation

        try:
            selected_index = self._select_request_schema(request, job=job)
        except SchemaSelectionError as error:
            return EsiResult(
                input_index=input_index,
                request=validation.request,
                result=EsiFailure(
                    error=EsiError(code="schema_error", message=str(error))
                ),
            )
        if selected_index is None:
            return EsiResult(
                input_index=input_index,
                request=validation.request,
                result=EsiFailure(
                    error=EsiError(
                        code="schema_error", message="No schema index is configured"
                    )
                ),
            )
        try:
            runtime = build_runtime_http_request(request, index=selected_index)
        except Exception as error:  # noqa: BLE001
            return EsiResult(
                input_index=input_index,
                request=validation.request,
                result=EsiFailure(
                    error=EsiError(
                        code="validation_error",
                        message=str(error) or error.__class__.__name__,
                    )
                ),
            )
        operation = selected_index.operations[request.operation_id]
        cache_status: CacheCheckStatus
        if runtime.method != "GET" or operation.pagination in {"cursor", "from-id"}:
            cache_status = "not-cacheable"
            return EsiResult(
                input_index=input_index,
                request=validation.request,
                result=EsiCacheStatus(cache_status=cache_status),
            )

        cache_key = runtime.cache_key
        authorization = request.authorization
        if isinstance(authorization, EsiAuthorization):
            if not isinstance(self._auth, IdentifiedAuthBackend):
                return EsiResult(
                    input_index=input_index,
                    request=validation.request,
                    result=EsiCacheStatus(cache_status="not-cacheable"),
                )
            try:
                credential_id = await self._auth.lookup_credential_id(
                    credential_name=authorization.credential_name
                )
                if credential_id is None:
                    return EsiResult(
                        input_index=input_index,
                        request=validation.request,
                        result=EsiFailure(
                            error=EsiError(
                                code="auth_error",
                                message=(
                                    "Authorization backend returned no usable "
                                    "credential identity"
                                ),
                            )
                        ),
                    )
                if not await self._auth.authorization_valid(
                    credential_id=credential_id,
                    character_id=authorization.character_id,
                ):
                    return EsiResult(
                        input_index=input_index,
                        request=validation.request,
                        result=EsiFailure(
                            error=EsiError(
                                code="auth_error",
                                message="Cached authorization is no longer available",
                            )
                        ),
                    )
            except Exception:  # noqa: BLE001
                return EsiResult(
                    input_index=input_index,
                    request=validation.request,
                    result=EsiFailure(
                        error=EsiError(
                            code="auth_error",
                            message="Unable to resolve authorization identity",
                        )
                    ),
                )
            cache_key = (
                f"{cache_key}:credential:{credential_id}:"
                f"character:{authorization.character_id}"
            )

        if self._cache is None:
            return EsiResult(
                input_index=input_index,
                request=validation.request,
                result=EsiCacheStatus(cache_status="not-cached"),
            )
        try:
            cached = await self._cache.get(cache_key)
        except Exception as error:  # noqa: BLE001
            return EsiResult(
                input_index=input_index,
                request=validation.request,
                result=EsiFailure(
                    error=EsiError(
                        code="cache_error",
                        message=str(error) or error.__class__.__name__,
                    )
                ),
            )
        if not isinstance(cached, CachedHttpResponse):
            if cached is not None:
                return EsiResult(
                    input_index=input_index,
                    request=validation.request,
                    result=EsiFailure(
                        error=EsiError(
                            code="cache_error",
                            message="Cached response has an invalid type",
                        )
                    ),
                )
            return EsiResult(
                input_index=input_index,
                request=validation.request,
                result=EsiCacheStatus(cache_status="not-cached"),
            )
        if operation.pagination == "x-pages" and cached.page_count is None:
            return EsiResult(
                input_index=input_index,
                request=validation.request,
                result=EsiCacheStatus(cache_status="not-cached"),
            )

        cacheable, expires_at, revalidate = evaluate_http_cache_policy(
            cached.headers,
            received_at=cached.received_at,
            now=Instant.now(),
        )
        if not cacheable:
            return EsiResult(
                input_index=input_index,
                request=validation.request,
                result=EsiCacheStatus(cache_status="not-cacheable"),
            )
        normalized_headers = {
            name.casefold(): value for name, value in cached.headers.items()
        }
        revalidatable = bool(
            normalized_headers.get("etag") or normalized_headers.get("last-modified")
        )
        return EsiResult(
            input_index=input_index,
            request=validation.request,
            result=EsiCacheStatus(
                cache_status="expired" if revalidate else "fresh",
                expires_at=(
                    expires_at.format_iso() if expires_at is not None else msgspec.UNSET
                ),
                revalidatable=revalidatable,
            ),
        )

    async def _run_job(
        self,
        input_value: RequestBatchInput,
        queue: asyncio.Queue[object],
        job: EveLinkJob,
    ) -> None:
        accepted = 0
        completed = 0
        cache_hits = 0
        failed = 0
        rate_limit_420_count = 0
        rate_limit_429_count = 0
        cumulative_wait = 0.0
        active: dict[asyncio.Task[EsiResult], tuple[object, int]] = {}

        async def submitted_items() -> AsyncIterator[RequestInput]:
            try:
                if isinstance(
                    input_value,
                    (EsiRequest, Mapping, DecodedRequest, InvalidRequestRecord),
                ):
                    yield cast(RequestInput, input_value)
                elif isinstance(input_value, AsyncIterable):
                    async for submitted in input_value:
                        yield submitted
                else:
                    for submitted in input_value:
                        yield submitted
            except Exception as error:
                raise _InputSourceFailure(
                    str(error) or error.__class__.__name__
                ) from error

        async def execute(submitted: RequestInput, input_index: int) -> EsiResult:
            job.set_request_outcome(False)
            try:
                result = await self._execute_one(submitted, input_index, job=job)
            except BlockingOperationCancelled as error:
                job.error = EsiError(code="backend_error", message=str(error))
                raise
            current = asyncio.current_task()
            assert current is not None
            job.pending_results[current] = result
            await publish_result(current, result)
            return result

        async def publish_result(
            task: asyncio.Task[EsiResult],
            result: EsiResult,
        ) -> None:
            nonlocal completed, failed
            nonlocal rate_limit_420_count, rate_limit_429_count
            nonlocal cache_hits
            if isinstance(result.result, EsiFailure):
                status = result.result.error.http_status
                if status == 420:
                    rate_limit_420_count += 1
                elif status == 429:
                    rate_limit_429_count += 1
            completed += 1
            if (
                isinstance(result.result, EsiSuccess)
                and result.result.cache_status == "hit"
            ):
                cache_hits += 1
            failed += isinstance(result.result, (EsiFailure, EsiInvalid))
            job.progress_state = msgspec.structs.replace(
                job.progress_state,
                accepted=accepted,
                completed=completed,
                cache_hits=cache_hits,
                failed=failed,
                rate_limit_420_count=rate_limit_420_count,
                rate_limit_429_count=rate_limit_429_count,
                cumulative_rate_limit_wait_seconds=cumulative_wait,
            )
            await job.publish(result)
            job.pending_results.pop(task, None)
            job.request_outcomes.pop(task, None)

        async def drain_one() -> None:
            done, _ = await asyncio.wait(active, return_when=asyncio.FIRST_COMPLETED)
            for task in done:
                active.pop(task)
                task.result()

        try:
            await self._pin_job_schema(job)
            try:
                async for submitted in submitted_items():
                    input_index = accepted
                    accepted += 1
                    job.progress_state = msgspec.structs.replace(
                        job.progress_state, accepted=accepted
                    )
                    task = asyncio.create_task(execute(submitted, input_index))
                    active[task] = (submitted, input_index)
                    result_limit = max(1, queue.maxsize - 2)
                    submission_limit = min(
                        self.settings.max_in_flight, result_limit + 1
                    )
                    if len(active) >= submission_limit:
                        await drain_one()
            except _InputSourceFailure as error:
                job.error = EsiError(
                    code="job_error",
                    message=str(error),
                )
                job.progress_state = msgspec.structs.replace(
                    job.progress_state, state="failed"
                )
            while active:
                await drain_one()
        except asyncio.CancelledError as error:
            if isinstance(error, BlockingOperationCancelled):
                job.error = EsiError(code="backend_error", message=str(error))
            for task in active:
                if not task.done():
                    task.cancel()
            results = await asyncio.gather(*active, return_exceptions=True)
            cancelled = 0
            for task, outcome in zip(active, results, strict=True):
                submitted, input_index = active[task]
                if isinstance(outcome, EsiResult):
                    continue
                pending = job.pending_results.pop(task, None)
                if pending is not None:
                    if not job.closed:
                        queue.put_nowait(pending)
                    job.request_outcomes.pop(task, None)
                    continue
                if isinstance(outcome, BlockingOperationCancelled):
                    job.error = EsiError(code="backend_error", message=str(outcome))
                if not job.closed:
                    queue.put_nowait(
                        EsiResult(
                            input_index=input_index,
                            request=_cancelled_request(submitted),
                            result=EsiFailure(
                                error=EsiError(
                                    code="cancelled",
                                    message="cancelled",
                                    outcome_unknown=(
                                        True
                                        if job.request_outcome(task=task)
                                        else msgspec.UNSET
                                    ),
                                )
                            ),
                        )
                    )
                completed += 1
                cancelled += 1
                job.request_outcomes.pop(task, None)
            job.progress_state = msgspec.structs.replace(
                job.progress_state,
                accepted=accepted,
                completed=completed,
                failed=failed,
                rate_limit_420_count=rate_limit_420_count,
                rate_limit_429_count=rate_limit_429_count,
                cumulative_rate_limit_wait_seconds=cumulative_wait,
                cancelled=cancelled,
            )
            return
        except Exception as error:  # noqa: BLE001
            job_error = EsiError(
                code="job_error",
                message=str(error) or error.__class__.__name__,
            )
            job.error = job_error
            job.progress_state = msgspec.structs.replace(
                job.progress_state, state="failed"
            )
            await asyncio.sleep(0)
            for task in active:
                if not task.done():
                    task.cancel()
            outcomes = await asyncio.gather(*active, return_exceptions=True)
            for task, _outcome in zip(active, outcomes, strict=True):
                pending = job.pending_results.pop(task, None)
                if pending is not None and not job.closed:
                    queue.put_nowait(pending)
                job.request_outcomes.pop(task, None)
        finally:
            job.finish()

    def _is_retryable_response(self, response: HttpResponse) -> bool:
        """Return whether a response is eligible for a bounded GET retry."""
        return response.status >= 500 or response.status in (408, 425, 499)

    async def _send_with_retries(
        self,
        *,
        http_request: HttpRequest,
        operation_id: str,
        bucket: str,
        additional_buckets: tuple[str, ...] = (),
        job: EveLinkJob | None,
        sender: PageSender | None = None,
    ) -> HttpResponse:
        """Send a GET with at most two eligible retries."""
        if http_request.method != "GET":
            return await self._send_once(
                http_request=http_request,
                bucket=bucket,
                additional_buckets=additional_buckets,
                job=job,
                sender=sender,
            )
        last_response: HttpResponse | None = None
        last_error: Exception | None = None
        for attempt in range(3):
            try:
                response = await self._send_once(
                    http_request=http_request,
                    bucket=bucket,
                    additional_buckets=additional_buckets,
                    job=job,
                    sender=sender,
                )
            except CacheBackendError, RateLimitOperationError:
                raise
            except HttpBackendError as error:
                status = error.http_status
                if (
                    status is not None
                    and status < 500
                    and status not in (408, 425, 499)
                ):
                    raise
                last_error = error
                if attempt >= 2:
                    raise
            except Exception as error:
                last_error = error
                if attempt >= 2:
                    raise
            else:
                last_response = response
                _LOGGER.debug(
                    "ESI attempt operation=%s attempt=%d status=%d",
                    operation_id,
                    attempt + 1,
                    response.status,
                )
                if (
                    response.status in (420, 429)
                    or response.status == 520
                    and response.monolith_retry_after is not None
                ):
                    return response
                if not self._is_retryable_response(response) or attempt >= 2:
                    return response
            await asyncio.sleep(retry_delay(attempt))
        if last_response is not None:
            return last_response
        if last_error is not None:
            raise last_error
        raise RuntimeError("HTTP retry loop ended without a response")

    async def _send_transport_attempt(
        self,
        request: HttpRequest,
        *,
        sender: PageSender,
        job: EveLinkJob | None,
    ) -> HttpResponse:
        """Count a job's finished transport call, including failure or cancellation."""
        try:
            return await sender(request)
        finally:
            if job is not None:
                job.progress_state = msgspec.structs.replace(
                    job.progress_state,
                    network_requests_completed=(
                        job.progress_state.network_requests_completed + 1
                    ),
                )

    async def _send_once(
        self,
        *,
        http_request: HttpRequest,
        bucket: str,
        additional_buckets: tuple[str, ...] = (),
        job: EveLinkJob | None,
        sender: PageSender | None = None,
    ) -> HttpResponse:
        """Reserve and send one HTTP attempt."""
        reservations: tuple[object, ...] = ()
        applicable_buckets = tuple(dict.fromkeys((bucket, *additional_buckets)))
        if self._rate_limit is not None:
            reservations = await self._reserve_attempt(applicable_buckets, job=job)
        send_started = False
        attempt_timeout: asyncio.Timeout | None = None
        try:
            async with self._request_slots:
                await self._wait_for_request_start()
                reservation_deadline = _reservation_deadline(reservations)
                remaining = (
                    max(
                        0.0,
                        (
                            reservation_deadline.timestamp(unit="nanosecond")
                            - Instant.now().timestamp(unit="nanosecond")
                        )
                        / 1_000_000_000,
                    )
                    if reservation_deadline is not None
                    else None
                )
                if remaining == 0:
                    await self._release_unsent_attempt(reservations)
                    reservations = ()
                    raise RateLimitOperationError(
                        "Rate-limit reservation expired before network send"
                    )
                if job is not None:
                    job.set_request_outcome(
                        http_request.method
                        not in {
                            "GET",
                            "HEAD",
                            "OPTIONS",
                            "TRACE",
                        }
                    )
                send = sender if sender is not None else self._transport.send
                send_started = True
                attempt_timeout = asyncio.timeout(remaining)
                async with attempt_timeout:
                    response = await self._send_transport_attempt(
                        http_request, sender=send, job=job
                    )
        except asyncio.CancelledError:
            if not send_started and reservations and self._rate_limit is not None:
                await self._release_unsent_attempt(reservations)
            raise
        except HttpBackendError as error:
            if error.http_status is not None:
                await self._invalidate_after_response(http_request, error.http_status)
            raise
        except TimeoutError as error:
            if attempt_timeout is not None and attempt_timeout.expired():
                raise HttpBackendError(
                    "HTTP attempt exceeded its reservation deadline"
                ) from error
            raise
        await self._invalidate_after_response(http_request, response.status)
        if job is not None:
            job.set_request_outcome(False)
        if reservations and self._rate_limit is not None:
            try:
                await self._release_attempt(
                    reservations,
                    response=response,
                    buckets=applicable_buckets,
                )
            except RateLimitOperationError as release_error:
                if response.status in (420, 429):
                    try:
                        await self._persist_response_cooldown(response, bucket=bucket)
                    except Exception as cooldown_error:
                        raise RateLimitOperationError(
                            f"{release_error}; unable to persist cooldown: "
                            f"{cooldown_error}",
                            http_status=response.status,
                        ) from cooldown_error
                raise
        return response

    async def _wait_for_request_start(self) -> None:
        """Pace request starts without holding the rate-state transaction."""
        async with self._start_lock:
            now = monotonic()
            delay = max(0.0, self._next_start_at - now)
            if delay:
                await asyncio.sleep(delay)
            now = monotonic()
            self._next_start_at = max(self._next_start_at, now) + self._start_interval

    async def _send_schema_request(self, request: HttpRequest) -> HttpResponse:
        """Apply request pacing, retries, and available rate state to metadata."""
        bucket = f"esi:schema:{request.method}:{request.url}"
        if self._rate_limit is not None:
            cooldown = await self._rate_limit.remaining_cooldown(
                bucket=GLOBAL_ERROR_LIMIT_BUCKET
            )
            if cooldown is not None:
                raise RateLimitOperationError(
                    f"Rate-limit cooldown active for '{GLOBAL_ERROR_LIMIT_BUCKET}'"
                )
        response = await self._send_with_retries(
            http_request=request,
            operation_id="SchemaMetadata",
            bucket=bucket,
            job=None,
            sender=self._transport.send,
        )
        if response.status in (420, 429) or (
            response.status == 520 and response.monolith_retry_after is not None
        ):
            await self._persist_response_cooldown(response, bucket=bucket)
        return response

    async def _release_unsent_attempt(self, reservations: tuple[object, ...]) -> None:
        """Release capacity when cancellation happened before network send."""
        rate_limit = self._rate_limit
        if rate_limit is None:
            return
        try:
            released = all(
                [
                    await rate_limit.release(reservation, used=0)
                    for reservation in reservations
                ]
            )
        except Exception as error:
            raise RateLimitOperationError(
                f"Unable to release unsent rate-limit reservation: {error}"
            ) from error
        if not released:
            raise RateLimitOperationError(
                "Rate-limit reservation was missing before network send"
            )

    async def _reserve_attempt(
        self,
        buckets: tuple[str, ...],
        *,
        job: EveLinkJob | None = None,
    ) -> tuple[object, ...]:
        rate_limit = self._rate_limit
        if rate_limit is None:
            raise RateLimitOperationError("No rate-limit backend is configured")
        while True:
            try:
                if len(buckets) == 1:
                    reservation = await rate_limit.reserve(bucket=buckets[0], cost=5)
                    reservations = () if reservation is None else (reservation,)
                else:
                    reservations = await rate_limit.reserve_many(
                        buckets=buckets, cost=5
                    )
            except RateLimitCapacityError as error:
                delay = max(
                    0.0,
                    (
                        error.available_at.timestamp(unit="nanosecond")
                        - Instant.now().timestamp(unit="nanosecond")
                    )
                    / 1_000_000_000,
                )
                if job is not None:
                    job.rate_limit_wait_seconds += delay
                await asyncio.sleep(delay)
                continue
            except Exception as error:
                raise RateLimitOperationError(
                    f"Unable to reserve rate-limit buckets {buckets}: {error}"
                ) from error
            break
        if not reservations or len(reservations) != len(buckets):
            raise RateLimitOperationError("Rate-limit backend returned no reservation")
        return reservations

    async def _release_attempt(
        self,
        reservations: tuple[object, ...],
        *,
        response: HttpResponse,
        buckets: tuple[str, ...],
    ) -> None:
        rate_limit = self._rate_limit
        if rate_limit is None:
            raise RateLimitOperationError(
                "No rate-limit backend is configured", http_status=response.status
            )
        used = _header_integer(response.headers, name="x-ratelimit-used")
        remaining = _header_integer(response.headers, name="x-ratelimit-remaining")
        normalized_headers = {
            name.casefold(): value for name, value in response.headers.items()
        }
        for header_name, parsed in (
            ("X-Ratelimit-Used", used),
            ("X-Ratelimit-Remaining", remaining),
        ):
            if header_name.casefold() in normalized_headers and parsed is None:
                _LOGGER.warning("Invalid %s header", header_name)
        if "x-ratelimit-group" in normalized_headers and (
            "x-ratelimit-limit" not in normalized_headers
        ):
            _LOGGER.warning("Missing X-Ratelimit-Limit header")
        if (
            "x-ratelimit-limit" in normalized_headers
            and "x-ratelimit-group" not in normalized_headers
        ):
            _LOGGER.warning("Missing X-Ratelimit-Group header")
        learned = _response_rate_limit(response)
        if (
            "x-ratelimit-group" in normalized_headers
            and "x-ratelimit-limit" in normalized_headers
            and learned is None
        ):
            _LOGGER.warning("Invalid X-Ratelimit-Limit header")
        try:
            reconciliations: list[RateLimitReconciliation] = []
            for reservation, source_bucket in zip(reservations, buckets, strict=True):
                route_scoped = not source_bucket.startswith("esi:group:")
                observed_bucket = (
                    f"esi:group:{learned[0]}:{_bucket_identity(source_bucket)}"
                    if learned is not None
                    else None
                )
                target_bucket = (
                    observed_bucket if learned is not None and route_scoped else None
                )
                reconciled_bucket = target_bucket or source_bucket
                reconciliations.append(
                    RateLimitReconciliation(
                        reservation=reservation,
                        used=(
                            _response_token_cost(response.status)
                            if used is None
                            else used
                        ),
                        remaining=(
                            remaining if reconciled_bucket == observed_bucket else None
                        ),
                        target_bucket=target_bucket,
                        max_tokens=(
                            learned[1]
                            if learned is not None and target_bucket is not None
                            else None
                        ),
                        window=(
                            learned[2]
                            if learned is not None and target_bucket is not None
                            else None
                        ),
                    )
                )
            if len(reconciliations) == 1:
                reconciliation = reconciliations[0]
                released = await rate_limit.release(
                    reconciliation.reservation,
                    used=reconciliation.used,
                    remaining=reconciliation.remaining,
                    target_bucket=reconciliation.target_bucket,
                    max_tokens=reconciliation.max_tokens,
                    window=reconciliation.window,
                )
            else:
                released = await rate_limit.release_many(tuple(reconciliations))
        except Exception as error:
            raise RateLimitOperationError(
                f"Unable to release rate-limit reservation: {error}",
                http_status=response.status,
            ) from error
        if not released:
            raise RateLimitOperationError(
                "Rate-limit reservation was missing during release",
                http_status=response.status,
            )

    async def _persist_response_cooldown(
        self, response: HttpResponse, *, bucket: str
    ) -> None:
        rate_limit = self._rate_limit
        if rate_limit is None:
            return
        if response.status == 420:
            deadline = response.error_limit_reset
            buckets = (GLOBAL_ERROR_LIMIT_BUCKET,)
        elif response.status == 520:
            deadline = response.monolith_retry_after
            buckets = (bucket,)
        else:
            deadline = response.retry_after
            if deadline is None and response.status == 429:
                deadline = Instant.now().add(seconds=60).format_iso()
            buckets = (bucket,)
            learned = _response_rate_limit(response)
            if learned is not None:
                group_bucket = f"esi:group:{learned[0]}:{_bucket_identity(bucket)}"
                if group_bucket != bucket:
                    buckets = (bucket, group_bucket)
        if deadline is not None:
            for target in buckets:
                await rate_limit.set_cooldown(bucket=target, deadline=deadline)

    async def _invalidate_after_response(
        self, request: HttpRequest, status: int
    ) -> None:
        cache = self._cache
        if (
            request.method in {"GET", "HEAD", "OPTIONS", "TRACE"}
            or not 200 <= status < 400
            or not isinstance(cache, FencedCacheBackend)
        ):
            return
        try:
            await cache.invalidate_target(target_uri(request))
        except Exception as error:
            raise CacheInvalidationError(
                f"Unable to invalidate response cache after HTTP {status}: {error}",
                http_status=status,
            ) from error

    async def _execute_one(
        self,
        submitted: RequestInput,
        input_index: int,
        *,
        job: EveLinkJob | None = None,
        cache_conflicts: int = 0,
        pinned_index: OperationIndex | None = None,
        page_progress: PageProgress | None = None,
    ) -> EsiResult:
        if isinstance(submitted, InvalidRequestRecord):
            return EsiResult(
                input_index=input_index,
                request=(
                    sanitize_submitted(submitted.submitted)
                    if submitted.submitted is not None
                    else None
                ),
                result=(
                    EsiFailure(error=submitted.error)
                    if submitted.error.code == "invalid_json"
                    else EsiInvalid(errors=[submitted.error])
                ),
            )
        try:
            if isinstance(submitted, DecodedRequest):
                request = submitted.request
            elif isinstance(submitted, EsiRequest):
                request = submitted
            else:
                request = msgspec.convert(submitted, type=EsiRequest)
        except msgspec.ValidationError as error:
            return EsiResult(
                input_index=input_index,
                request=None,
                result=EsiFailure(
                    error=EsiError(code="invalid_request", message=str(error))
                ),
            )

        safe_request = sanitize_submitted(
            submitted.submitted
            if isinstance(submitted, DecodedRequest)
            else msgspec.to_builtins(request)
        )
        operation_id = request.operation_id
        try:
            selected_index = (
                pinned_index
                if pinned_index is not None
                else self._select_request_schema(request, job=job)
            )
        except SchemaSelectionError as error:
            return EsiResult(
                input_index=input_index,
                request=safe_request,
                result=EsiFailure(
                    error=EsiError(code="schema_error", message=str(error))
                ),
            )

        if selected_index is not None:
            errors = validate_request_parameters(request, index=selected_index)
            if errors:
                return EsiResult(
                    input_index=input_index,
                    request=safe_request,
                    result=EsiInvalid(errors=errors),
                )
            try:
                runtime = build_runtime_http_request(request, index=selected_index)
            except Exception as error:  # noqa: BLE001
                return EsiResult(
                    input_index=input_index,
                    request=safe_request,
                    result=EsiFailure(
                        error=EsiError(
                            code="validation_error",
                            message=str(error) or error.__class__.__name__,
                        )
                    ),
                )
            http_request = runtime.http
            cache_key = runtime.cache_key
        else:
            http_request = HttpRequest(
                method="GET",
                url=f"https://esi.evetech.net/latest/{operation_id}",
            )
            cache_key = f"eve-link:http:GET:{http_request.url}"

        pagination_strategy = (
            selected_index.operations[operation_id].pagination
            if selected_index is not None
            else "undetermined"
        )
        declared_paginated = pagination_strategy == "x-pages"
        uses_paginator = self._paginator is not None and (
            declared_paginated or selected_index is None
        )
        unsafe_method = http_request.method not in {"GET", "HEAD", "OPTIONS", "TRACE"}
        if (
            unsafe_method
            and self._cache is not None
            and not isinstance(self._cache, FencedCacheBackend)
        ):
            return EsiResult(
                input_index=input_index,
                request=safe_request,
                result=EsiFailure(
                    error=EsiError(
                        code="cache_error",
                        message="State-changing requests require a fenced cache",
                    )
                ),
            )
        if unsafe_method and declared_paginated:
            return EsiResult(
                input_index=input_index,
                request=safe_request,
                result=EsiFailure(
                    error=EsiError(
                        code="pagination_error",
                        message="State-changing paginated requests are unsupported",
                    )
                ),
            )
        authorization = request.authorization
        authorized = isinstance(authorization, EsiAuthorization)
        credential_id: str | None = None
        token: str | None = None
        if isinstance(authorization, EsiAuthorization):
            if self._auth is None:
                return EsiResult(
                    input_index=input_index,
                    request=safe_request,
                    result=EsiFailure(
                        error=EsiError(
                            code="auth_error",
                            message="No authentication backend is configured",
                        )
                    ),
                )
            try:
                if isinstance(self._auth, IdentifiedAuthBackend):
                    credential_id = await self._auth.lookup_credential_id(
                        credential_name=authorization.credential_name,
                    )
                    token = None
                else:
                    token = await self._auth.lookup_token(
                        credential_name=authorization.credential_name,
                        character_id=authorization.character_id,
                    )
            except Exception:  # noqa: BLE001
                return EsiResult(
                    input_index=input_index,
                    request=safe_request,
                    result=EsiFailure(
                        error=EsiError(
                            code="auth_error",
                            message="Unable to obtain authorization from the backend",
                        )
                    ),
                )
            if not isinstance(token, str) and credential_id is None:
                return EsiResult(
                    input_index=input_index,
                    request=safe_request,
                    result=EsiFailure(
                        error=EsiError(
                            code="auth_error",
                            message="Authorization backend returned no usable token",
                        )
                    ),
                )
            if isinstance(token, str) and token:
                http_request = HttpRequest(
                    method=http_request.method,
                    url=http_request.url,
                    headers={
                        **http_request.headers,
                        "Authorization": f"Bearer {token}",
                    },
                    query=http_request.query,
                    body=http_request.body,
                )
        # Protected responses need a resolved credential ID in their cache key.
        cache = (
            self._cache
            if http_request.method == "GET"
            and pagination_strategy not in {"cursor", "from-id"}
            else None
        )
        if authorized and credential_id is None:
            cache = None
        if authorized and credential_id is not None:
            cache_key = (
                f"{cache_key}:credential:{credential_id}:"
                f"character:{authorization.character_id}"
            )
        started = asyncio.get_running_loop().time()
        previous_page_progress = page_progress
        fenced_cache = cache if isinstance(cache, FencedCacheBackend) else None
        generation: str | None = None
        route_bucket: str | None = None
        bucket = f"esi:public:{operation_id}"
        cached: object | None = None
        response: HttpResponse | None = None
        try:
            conditional_request = http_request
            has_validators = False
            if cache is not None:
                if fenced_cache is not None:
                    generation = await fenced_cache.target_generation(
                        target_uri(http_request)
                    )
                cached = await cache.get(cache_key)
                if (
                    fenced_cache is not None
                    and cached is not None
                    and (
                        not isinstance(cached, CachedHttpResponse) or not cached.version
                    )
                ):
                    raise CacheBackendError("Cached response has no valid version")
                if isinstance(cached, CachedHttpResponse):
                    cacheable, _, revalidate = evaluate_http_cache_policy(
                        cached.headers,
                        received_at=cached.received_at,
                        now=Instant.now(),
                    )
                    if (
                        cached.status == 200
                        and cacheable
                        and not revalidate
                        and (not declared_paginated or cached.page_count is not None)
                    ):
                        if (
                            authorized
                            and credential_id is not None
                            and isinstance(self._auth, IdentifiedAuthBackend)
                            and not await self._auth.authorization_valid(
                                credential_id=credential_id,
                                character_id=authorization.character_id,
                            )
                        ):
                            return EsiResult(
                                input_index=input_index,
                                request=safe_request,
                                result=EsiFailure(
                                    error=EsiError(
                                        code="auth_error",
                                        message=(
                                            "Cached authorization is no longer "
                                            "available"
                                        ),
                                    )
                                ),
                            )
                        response = HttpResponse(
                            status=cached.status,
                            data=cached.data,
                            headers=cached.headers,
                            received_at=cached.received_at,
                            cache_status="hit",
                            page_count=cached.page_count,
                        )
                    elif fenced_cache is not None and not uses_paginator:
                        headers = {
                            name.casefold(): value
                            for name, value in cached.headers.items()
                        }
                        validators: dict[str, str] = {}
                        if headers.get("etag"):
                            validators["If-None-Match"] = headers["etag"]
                        if headers.get("last-modified"):
                            validators["If-Modified-Since"] = headers["last-modified"]
                        if validators:
                            conditional_request = msgspec.structs.replace(
                                http_request,
                                headers={**http_request.headers, **validators},
                            )
                            has_validators = True
            if response is None:
                if isinstance(authorization, EsiAuthorization) and isinstance(
                    self._auth, IdentifiedAuthBackend
                ):
                    try:
                        resolved = await self._auth.lookup_authorization(
                            credential_name=authorization.credential_name,
                            character_id=authorization.character_id,
                        )
                    except Exception:  # noqa: BLE001
                        return EsiResult(
                            input_index=input_index,
                            request=safe_request,
                            result=EsiFailure(
                                error=EsiError(
                                    code="auth_error",
                                    message=(
                                        "Unable to obtain authorization from backend"
                                    ),
                                )
                            ),
                        )
                    if resolved is None:
                        return EsiResult(
                            input_index=input_index,
                            request=safe_request,
                            result=EsiFailure(
                                error=EsiError(
                                    code="auth_error",
                                    message=(
                                        "Authorization backend returned no usable token"
                                    ),
                                )
                            ),
                        )
                    resolved_id, token = resolved
                    if credential_id != resolved_id:
                        return EsiResult(
                            input_index=input_index,
                            request=safe_request,
                            result=EsiFailure(
                                error=EsiError(
                                    code="auth_error",
                                    message="Credential identity changed during request",
                                )
                            ),
                        )
                    http_request = msgspec.structs.replace(
                        http_request,
                        headers={
                            **http_request.headers,
                            "Authorization": f"Bearer {token}",
                        },
                    )
                    conditional_request = msgspec.structs.replace(
                        conditional_request,
                        headers={
                            **conditional_request.headers,
                            "Authorization": f"Bearer {token}",
                        },
                    )
                identity = _request_identity(authorization, credential_id)
                route_bucket = f"esi:{identity}:{operation_id}"
                bucket = route_bucket
                additional_buckets: tuple[str, ...] = ()
                if self._rate_limit is not None:
                    try:
                        rate_limit_metadata = (
                            selected_index.operations[operation_id].rate_limit
                            if selected_index is not None
                            else None
                        )
                        learned_policy = await self._rate_limit.resolve_bucket(
                            route_bucket
                        )
                        learned_bucket: str | None = None
                        if learned_policy is not None:
                            learned_bucket, max_tokens, window_seconds = learned_policy
                            await self._rate_limit.configure_bucket(
                                bucket=learned_bucket,
                                max_tokens=max_tokens,
                                window=timedelta(seconds=window_seconds),
                            )
                        if rate_limit_metadata is not None:
                            bucket = f"esi:group:{rate_limit_metadata.group}:{identity}"
                            await self._rate_limit.configure_bucket(
                                bucket=bucket,
                                max_tokens=rate_limit_metadata.max_tokens,
                                window=rate_limit_metadata.window_duration,
                            )
                            if learned_bucket is not None and learned_bucket != bucket:
                                additional_buckets = (learned_bucket,)
                        elif learned_bucket is not None:
                            bucket = learned_bucket
                        active_bucket: str | None = None
                        for scope in (
                            GLOBAL_ERROR_LIMIT_BUCKET,
                            bucket,
                            *additional_buckets,
                        ):
                            if (
                                await self._rate_limit.remaining_cooldown(bucket=scope)
                                is not None
                            ):
                                active_bucket = scope
                                break
                    except Exception as error:  # noqa: BLE001
                        return EsiResult(
                            input_index=input_index,
                            request=safe_request,
                            result=EsiFailure(
                                error=EsiError(
                                    code="rate_limit_error",
                                    message=(
                                        "Authenticated request backend failed"
                                        if authorized
                                        else str(error) or error.__class__.__name__
                                    ),
                                )
                            ),
                        )
                    if active_bucket is not None:
                        return EsiResult(
                            input_index=input_index,
                            request=safe_request,
                            result=EsiFailure(
                                error=EsiError(
                                    code="rate_limit_error",
                                    message=(
                                        f"Rate-limit cooldown active for {active_bucket}"
                                    ),
                                )
                            ),
                        )
                if declared_paginated and self._paginator is None:
                    raise PaginationError(
                        "X-Pages operation requires a configured pagination backend"
                    )
                if uses_paginator and self._paginator is not None:
                    if (
                        job is not None
                        and isinstance(self._paginator, ProgressPaginationBackend)
                        and (
                            not isinstance(self._paginator, XPagesCollector)
                            or self._paginator._supports_progress(
                                managed=self._rate_limit is not None
                            )
                        )
                    ):

                        def report_page_progress(current: PageProgress) -> None:
                            nonlocal previous_page_progress
                            previous = previous_page_progress
                            progress = job.progress_state
                            job.progress_state = msgspec.structs.replace(
                                progress,
                                pages_total=progress.pages_total
                                + current.total
                                - (previous.total if previous is not None else 0),
                                pages_completed=progress.pages_completed
                                + current.completed
                                - (previous.completed if previous is not None else 0),
                                paged_collections=progress.paged_collections
                                + int(previous is None),
                                pages_verifying=progress.pages_verifying
                                + int(current.phase == "verifying")
                                - int(
                                    previous is not None
                                    and previous.phase == "verifying"
                                ),
                                page_restarts=progress.page_restarts
                                + int(
                                    current.phase == "restarting"
                                    and (
                                        previous is None
                                        or previous.phase != "restarting"
                                    )
                                ),
                            )
                            previous_page_progress = current

                        async def send_progress_page(
                            page_request: HttpRequest, sender: PageSender
                        ) -> HttpResponse:
                            attempts = 0

                            async def record_attempt(
                                request: HttpRequest,
                            ) -> HttpResponse:
                                nonlocal attempts
                                if attempts:
                                    job.progress_state = msgspec.structs.replace(
                                        job.progress_state,
                                        page_retries=job.progress_state.page_retries
                                        + 1,
                                    )
                                attempts += 1
                                return await sender(request)

                            return await self._send_with_retries(
                                http_request=page_request,
                                operation_id=operation_id,
                                bucket=bucket,
                                additional_buckets=additional_buckets,
                                job=job,
                                sender=record_attempt,
                            )

                        try:
                            response = await self._paginator.collect_with_progress(
                                http_request,
                                send_page=send_progress_page,
                                on_progress=report_page_progress,
                            )
                        finally:
                            if (
                                previous_page_progress is not None
                                and previous_page_progress.phase == "verifying"
                            ):
                                job.progress_state = msgspec.structs.replace(
                                    job.progress_state,
                                    pages_verifying=job.progress_state.pages_verifying
                                    - 1,
                                )
                                previous_page_progress = msgspec.structs.replace(
                                    previous_page_progress, phase="collecting"
                                )
                    elif self._rate_limit is not None and isinstance(
                        self._paginator, ManagedPaginationBackend
                    ):

                        async def send_page(
                            page_request: HttpRequest, sender: PageSender
                        ) -> HttpResponse:
                            return await self._send_with_retries(
                                http_request=page_request,
                                operation_id=operation_id,
                                bucket=bucket,
                                additional_buckets=additional_buckets,
                                job=job,
                                sender=sender,
                            )

                        response = await self._paginator.collect_with_sender(
                            http_request, send_page=send_page
                        )
                    else:
                        reservations: tuple[object, ...] = ()
                        if self._rate_limit is not None:
                            reservations = await self._reserve_attempt(
                                tuple(dict.fromkeys((bucket, *additional_buckets))),
                                job=job,
                            )
                        response = await self._paginator.collect(http_request)
                        if reservations and self._rate_limit is not None:
                            await self._release_attempt(
                                reservations,
                                response=response,
                                buckets=tuple(
                                    dict.fromkeys((bucket, *additional_buckets))
                                ),
                            )
                else:
                    response = await self._send_with_retries(
                        http_request=conditional_request,
                        operation_id=operation_id,
                        bucket=bucket,
                        additional_buckets=additional_buckets,
                        job=job,
                    )
                    if response.status == 304 and fenced_cache is not None:
                        if has_validators and isinstance(cached, CachedHttpResponse):
                            response = HttpResponse(
                                status=cached.status,
                                data=cached.data,
                                headers=merge_revalidation_headers(
                                    cached.headers, response.headers
                                ),
                                received_at=response.received_at,
                                cache_status="revalidated",
                                page_count=cached.page_count,
                                http_elapsed=response.http_elapsed,
                            )
                        else:
                            response = await self._send_with_retries(
                                http_request=http_request,
                                operation_id=operation_id,
                                bucket=bucket,
                                additional_buckets=additional_buckets,
                                job=job,
                            )
        except PaginationRateLimit as error:
            response = error.response
        except Exception as error:  # noqa: BLE001
            if isinstance(error, HttpBackendError) and error.http_status in (420, 429):
                try:
                    await self._persist_response_cooldown(
                        HttpResponse(
                            status=error.http_status,
                            data=None,
                            retry_after=error.retry_after,
                            error_limit_reset=error.error_limit_reset,
                        ),
                        bucket=bucket,
                    )
                except Exception as cooldown_error:  # noqa: BLE001
                    error = RateLimitOperationError(
                        f"Unable to persist cooldown: {cooldown_error}",
                        http_status=error.http_status,
                    )
            code = _execution_error_code(error)
            return EsiResult(
                input_index=input_index,
                request=safe_request,
                result=EsiFailure(
                    error=EsiError(
                        code=code,
                        message=(
                            "Authenticated request backend failed"
                            + (
                                retry_after_detail(
                                    status=error.http_status,
                                    deadline=error.retry_after,
                                )
                                if isinstance(error, HttpBackendError)
                                else ""
                            )
                            if authorized
                            else str(error) or error.__class__.__name__
                        ),
                        http_status=error.http_status
                        if isinstance(
                            error,
                            (
                                HttpBackendError,
                                CacheInvalidationError,
                                RateLimitOperationError,
                            ),
                        )
                        and error.http_status is not None
                        else msgspec.UNSET,
                        server_error=None if code == "http_error" else msgspec.UNSET,
                        outcome_unknown=True
                        if job is not None and job.request_outcome()
                        else msgspec.UNSET,
                    )
                ),
            )

        if (
            self._rate_limit is not None
            and route_bucket is not None
            and selected_index is not None
        ):
            metadata = selected_index.operations[operation_id].rate_limit
            observation = _response_rate_limit(response)
            if (
                metadata is not None
                and observation is not None
                and observation[0] == metadata.group
            ):
                identity = (
                    (
                        f"credential:{credential_id}:"
                        f"character:{authorization.character_id}"
                    )
                    if isinstance(authorization, EsiAuthorization)
                    and credential_id is not None
                    else f"character:{authorization.character_id}"
                    if isinstance(authorization, EsiAuthorization)
                    else "public"
                )
                try:
                    await self._rate_limit.confirm_bucket(
                        route_bucket=route_bucket,
                        target_bucket=(f"esi:group:{metadata.group}:{identity}"),
                        max_tokens=metadata.max_tokens,
                        window=metadata.window_duration,
                    )
                except Exception as error:  # noqa: BLE001
                    return EsiResult(
                        input_index=input_index,
                        request=safe_request,
                        result=EsiFailure(
                            error=EsiError(
                                code="rate_limit_error",
                                message=(
                                    "Authenticated request backend failed"
                                    if authorized
                                    else str(error) or error.__class__.__name__
                                ),
                            )
                        ),
                    )

        if response.status in (429, 420) or (
            response.status == 520 and response.monolith_retry_after is not None
        ):
            deadline = (
                response.error_limit_reset
                if response.status == 420
                else (
                    response.monolith_retry_after
                    if response.status == 520
                    else response.retry_after
                )
            )
            try:
                await self._persist_response_cooldown(response, bucket=bucket)
            except Exception as error:  # noqa: BLE001
                return EsiResult(
                    input_index=input_index,
                    request=safe_request,
                    result=EsiFailure(
                        error=EsiError(
                            code="rate_limit_error",
                            message=(
                                "Authenticated request backend failed"
                                if authorized
                                else str(error) or error.__class__.__name__
                            ),
                            http_status=response.status,
                        )
                    ),
                )
            if response.status == 420 and deadline is None:
                message = "420 response has no valid error-limit reset"
            elif response.status == 520:
                message = (
                    f"520 Monolith rate limit response"
                    f"{f': {response.monolith_label}' if response.monolith_label else ''}"
                )
            elif response.status == 429:
                message = "429 rate limit response" + retry_after_detail(
                    status=response.status, deadline=deadline
                )
            else:
                message = "420 error limit response"
            warnings: list[EsiWarning] | msgspec.UnsetType = msgspec.UNSET
            if job is not None:
                if response.status == 429 and not job.warning_429_seen:
                    job.warning_429_seen = True
                    group = None
                    if isinstance(request.authorization, msgspec.UnsetType):
                        group = next(
                            (
                                value
                                for name, value in response.headers.items()
                                if name.casefold() == "x-ratelimit-group"
                            ),
                            None,
                        )
                    detail = f" bucket={group}" if group else ""
                    warnings = [
                        EsiWarning(
                            code="rate_limit_429",
                            message=f"HTTP 429 response{detail}",
                        )
                    ]
                elif response.status == 420 and not job.warning_420_seen:
                    job.warning_420_seen = True
                    warnings = [
                        EsiWarning(
                            code="rate_limit_420",
                            message="HTTP 420 error limit response",
                        )
                    ]
            safe_error = redact_server_error(
                response.data,
                sensitive_values=(token,) if token is not None else (),
            )
            return EsiResult(
                input_index=input_index,
                request=safe_request,
                result=EsiFailure(
                    error=EsiError(
                        code="rate_limit_error",
                        message=message,
                        http_status=response.status,
                        server_error=safe_error
                        if safe_error is not None
                        else msgspec.UNSET,
                    )
                ),
                warnings=warnings,
            )

        if not 200 <= response.status < 300:
            server_error = redact_server_error(
                response.data,
                sensitive_values=(token,) if token is not None else (),
            )
            return EsiResult(
                input_index=input_index,
                request=safe_request,
                result=EsiFailure(
                    error=EsiError(
                        code="http_error",
                        message=f"ESI returned HTTP {response.status}",
                        http_status=response.status,
                        server_error=server_error
                        if server_error is not None
                        else msgspec.UNSET,
                    )
                ),
            )

        http_elapsed = timedelta(
            seconds=max(0.0, asyncio.get_running_loop().time() - started)
        )
        received_at = receipt_instant(response.received_at)
        cacheable, expires_at, _ = evaluate_http_cache_policy(
            response.headers, received_at=received_at, now=Instant.now()
        )
        cache_status = response.cache_status
        unsupported = unsupported_vary(response.headers)
        if cache is not None and response.cache_status != "hit":
            try:
                if cacheable and response.status == 200:
                    cache_entry = CachedHttpResponse(
                        status=response.status,
                        headers=dict(response.headers),
                        data=response.data,
                        received_at=received_at.format_iso(),
                        expires_at=(
                            expires_at.format_iso() if expires_at is not None else None
                        ),
                        page_count=response.page_count,
                        version=str(uuid.uuid4()),
                    )
                    if fenced_cache is not None:
                        published = await fenced_cache.set_if_version(
                            cache_key,
                            cache_entry,
                            expected_version=cached.version
                            if isinstance(cached, CachedHttpResponse)
                            else None,
                            target_uri=target_uri(http_request),
                            expected_generation=generation,
                        )
                        if not published:
                            if cache_conflicts < 2:
                                return await self._execute_one(
                                    submitted,
                                    input_index,
                                    job=job,
                                    cache_conflicts=cache_conflicts + 1,
                                    pinned_index=selected_index,
                                    page_progress=previous_page_progress,
                                )
                            raise CacheBackendError("Cache publication conflict")
                    else:
                        await cache.set(cache_key, cache_entry)
                    if cache_status != "revalidated":
                        cache_status = "refreshed"
                elif cached is not None:
                    if fenced_cache is not None and isinstance(
                        cached, CachedHttpResponse
                    ):
                        removed = await fenced_cache.delete_if_version(
                            cache_key, expected_version=cached.version
                        )
                        if not removed:
                            if cache_conflicts < 2:
                                return await self._execute_one(
                                    submitted,
                                    input_index,
                                    job=job,
                                    cache_conflicts=cache_conflicts + 1,
                                    pinned_index=selected_index,
                                    page_progress=previous_page_progress,
                                )
                            raise CacheBackendError("Cache removal conflict")
                    else:
                        await cache.delete(cache_key)
            except Exception as error:  # noqa: BLE001
                _LOGGER.warning(
                    "HTTP cache operation failed operation=%s index=%d",
                    operation_id,
                    input_index,
                )
                return EsiResult(
                    input_index=input_index,
                    request=safe_request,
                    result=EsiFailure(
                        error=EsiError(
                            code="cache_error",
                            message=str(error) or error.__class__.__name__,
                            http_status=response.status,
                        )
                    ),
                )

        return EsiResult(
            input_index=input_index,
            request=safe_request,
            result=EsiSuccess(
                data=response.data,
                http_status=response.status,
                received_at=received_at.format_iso(),
                expires_at=expires_at.format_iso() if expires_at is not None else None,
                cache_status=cache_status
                if response.status != 204
                and cache_status in ("hit", "revalidated", "refreshed")
                else "not-cacheable",
                details=(
                    EsiDetails(
                        elapsed=http_elapsed,
                        http_elapsed=response.http_elapsed,
                        headers=(
                            _response_detail_headers(response)
                            if response.page_count is None
                            else msgspec.UNSET
                        ),
                        page_count=response.page_count
                        if response.page_count is not None
                        else msgspec.UNSET,
                    )
                    if job is not None and job.include_details
                    else msgspec.UNSET
                ),
            ),
            warnings=[
                EsiWarning(
                    code="unsupported_vary",
                    message=f"Unsupported Vary fields: {', '.join(unsupported)}",
                )
            ]
            if unsupported
            else msgspec.UNSET,
        )

    async def close(self) -> None:
        """Cancel active jobs and finish closing owned resources.

        Concurrent or repeated calls wait for the same cleanup. Caller cancellation
        propagates only after cleanup finishes, including repeated cancellation;
        cleanup failures are raised rather than hidden by cancellation.
        """
        if self._close_task is None:
            self._closed = True
            self._close_task = asyncio.create_task(self._close_resources())
        cleanup = self._close_task
        try:
            await asyncio.shield(cleanup)
        except asyncio.CancelledError:
            while not cleanup.done():
                try:
                    await asyncio.shield(cleanup)
                except asyncio.CancelledError:
                    continue
            if not cleanup.cancelled():
                cleanup.result()
            raise

    async def _close_resources(self) -> None:
        """Drain jobs before closing every owned resource."""
        try:
            await asyncio.gather(*(job.cancel() for job in self._jobs))
            if self._schema_init_task is not None:
                if not self._schema_init_task.cancelling():
                    self._schema_init_task.cancel()
                await asyncio.gather(self._schema_init_task, return_exceptions=True)
        finally:
            resources = self._owned_resource_stack
            self._owned_resource_stack = None
            if resources is not None:
                await resources.aclose()
            else:
                try:
                    if self._transport_owned:
                        await self._transport.close()
                finally:
                    if self._cache_owned and self._cache is not None:
                        close_method = getattr(self._cache, "close", None)
                        if callable(close_method):
                            close_result = close_method()
                            if inspect.isawaitable(close_result):
                                await close_result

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
