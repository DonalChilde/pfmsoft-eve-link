"""Tests for settings-driven default facade composition."""

import asyncio
from pathlib import Path

import pytest
from pfmsoft.eve_auth_manager.settings import EveAuthManagerSettings

from pfmsoft.eve_link import factory
from pfmsoft.eve_link.api import EveLink
from pfmsoft.eve_link.protocols import HttpRequest, HttpResponse
from pfmsoft.eve_link.schema_selection import SchemaSelection
from pfmsoft.eve_link.settings import get_settings


class _Resource:
    def __init__(self, *, name: str, closed: list[str]) -> None:
        self.name = name
        self.closed = closed


class _Transport(_Resource):
    def __init__(self, *, user_agent: str, closed: list[str]) -> None:
        super().__init__(name="transport", closed=closed)
        self.user_agent = user_agent

    async def send(self, request: HttpRequest) -> HttpResponse:
        raise AssertionError("factory construction must not send HTTP requests")

    async def close(self) -> None:
        self.closed.append(self.name)


class _Cache(_Resource):
    def __init__(self, *, directory: Path, closed: list[str]) -> None:
        super().__init__(name="cache", closed=closed)
        self.directory = directory

    def close(self) -> None:
        self.closed.append(self.name)


class _RateLimit(_Resource):
    def __init__(self, *, directory: Path, closed: list[str]) -> None:
        super().__init__(name="rate-limit", closed=closed)
        self.directory = directory

    async def close(self) -> None:
        self.closed.append(self.name)


class _SchemaProvider:
    def __init__(self, *, cache_directory: Path) -> None:
        self.cache_directory = cache_directory


class _Auth:
    def __init__(self, *, settings: EveAuthManagerSettings) -> None:
        self.settings = settings


class _Paginator:
    def __init__(self, *, transport: object, max_in_flight: int) -> None:
        self.transport = transport
        self.max_in_flight = max_in_flight


def _install_factories(
    monkeypatch: pytest.MonkeyPatch, closed: list[str]
) -> tuple[list[_Resource], list[Path], list[_Auth], list[_Paginator]]:
    """Replace external resources while preserving the factory composition path."""
    created: list[_Resource] = []
    schema_directories: list[Path] = []
    auth_adapters: list[_Auth] = []
    paginators: list[_Paginator] = []

    def transport_factory(*, user_agent: str) -> _Transport:
        resource = _Transport(user_agent=user_agent, closed=closed)
        created.append(resource)
        return resource

    def cache_factory(*, directory: Path) -> _Cache:
        resource = _Cache(directory=directory, closed=closed)
        created.append(resource)
        return resource

    def rate_limit_factory(*, directory: Path) -> _RateLimit:
        resource = _RateLimit(directory=directory, closed=closed)
        created.append(resource)
        return resource

    def schema_provider_factory(*, cache_directory: Path) -> _SchemaProvider:
        schema_directories.append(cache_directory)
        return _SchemaProvider(cache_directory=cache_directory)

    def auth_factory(*, settings: EveAuthManagerSettings) -> _Auth:
        adapter = _Auth(settings=settings)
        auth_adapters.append(adapter)
        return adapter

    def paginator_factory(*, transport: object, max_in_flight: int) -> _Paginator:
        paginator = _Paginator(transport=transport, max_in_flight=max_in_flight)
        paginators.append(paginator)
        return paginator

    monkeypatch.setattr(factory, "HttpTransportAdapter", transport_factory)
    monkeypatch.setattr(factory, "DiskCacheBackend", cache_factory)
    monkeypatch.setattr(factory, "PersistentRateLimitState", rate_limit_factory)
    monkeypatch.setattr(factory, "SchemaProvider", schema_provider_factory)
    monkeypatch.setattr(factory, "EveAuthManagerAdapter", auth_factory)
    monkeypatch.setattr(factory, "XPagesCollector", paginator_factory)
    return created, schema_directories, auth_adapters, paginators


def test_factory_composes_standard_backends_and_closes_in_reverse_order(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The factory uses resolved settings and owns each resource it creates."""
    app_dir = tmp_path / "app"
    settings = get_settings(app_dir)
    closed: list[str] = []
    created, schema_directories, auth_adapters, paginators = _install_factories(
        monkeypatch, closed
    )

    async def scenario() -> None:
        eve_link = await factory.create_eve_link(settings)

        assert isinstance(eve_link, EveLink)
        assert [resource.name for resource in created[:3]] == [
            "transport",
            "cache",
            "rate-limit",
        ]
        assert isinstance(created[1], _Cache)
        assert isinstance(created[2], _RateLimit)
        assert created[1].directory == app_dir / "http_cache"
        assert created[2].directory == app_dir / "rate_limit"
        assert schema_directories == [app_dir / "schema_cache"]
        assert eve_link.settings.max_in_flight == settings.max_in_flight
        assert auth_adapters[0].settings is settings.eve_auth_settings
        assert paginators[0].max_in_flight == settings.max_in_flight
        assert not app_dir.exists()

        async with eve_link:
            pass

        assert closed == ["rate-limit", "cache", "transport"]

    asyncio.run(scenario())


def test_factory_rolls_back_resources_when_schema_selection_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A later asynchronous composition failure closes earlier resources."""
    settings = get_settings(tmp_path / "app")
    closed: list[str] = []
    _install_factories(monkeypatch, closed)

    async def fail_selection(_transport: object, _provider: object) -> SchemaSelection:
        raise RuntimeError("schema selection failed")

    async def scenario() -> None:
        with pytest.raises(RuntimeError, match="schema selection failed"):
            await factory._create_eve_link(
                settings,
                schema_selection_factory=fail_selection,
            )

    asyncio.run(scenario())

    assert closed == ["rate-limit", "cache", "transport"]


def test_real_factory_keeps_schema_and_child_databases_lazy(tmp_path: Path) -> None:
    """Default construction opens no schema, auth, or SDE data store."""
    app_dir = tmp_path / "app"
    settings = get_settings(app_dir)

    async def scenario() -> None:
        eve_link = await factory.create_eve_link(settings)
        try:
            assert eve_link.schema_selection is None
            assert not settings.eve_auth_settings.authorization_database_path.exists()
            assert not settings.eve_sd_settings.sde_database_file.exists()
        finally:
            await eve_link.close()

    asyncio.run(scenario())


def test_direct_injected_transport_remains_caller_owned(tmp_path: Path) -> None:
    """Direct construction does not close injected backends by default."""

    class Transport:
        closed = False

        async def send(self, request: HttpRequest) -> HttpResponse:
            raise AssertionError("no request expected")

        async def close(self) -> None:
            self.closed = True

    transport = Transport()
    eve_link = EveLink(settings=get_settings(tmp_path / "app"), transport=transport)

    asyncio.run(eve_link.close())

    assert transport.closed is False
