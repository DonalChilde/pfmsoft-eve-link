"""Tests for eve-link authentication protocol adapter."""

import asyncio
from pathlib import Path
from types import SimpleNamespace
from typing import Self

from pfmsoft.eve_link.auth import EveAuthManagerAdapter
from pfmsoft.eve_link.protocols import AuthBackend, IdentifiedAuthBackend
from tests.pfmsoft.eve_link.settings_helpers import make_settings


class _FakeManager:
    def __init__(self) -> None:
        self.calls: list[dict[str, object]] = []
        self.entered = 0
        self.exited = 0

    def __enter__(self) -> Self:
        self.entered += 1
        return self

    def __exit__(self, *args: object) -> None:
        self.exited += 1

    def get_authorization_payload(self, **kwargs: object) -> dict[str, object]:
        self.calls.append(kwargs)
        return {
            "credential_id": "12345678-1234-5678-1234-567812345678",
            "character_id": kwargs["character_id"],
            "access_token": "secret-token",
            "expires_in": 3600,
        }

    def get_credential(self, **kwargs: object) -> object:
        self.calls.append(kwargs)
        return SimpleNamespace(credential_id="12345678-1234-5678-1234-567812345678")

    def get_character(self, **kwargs: object) -> object:
        self.calls.append(kwargs)
        return SimpleNamespace(character_id=kwargs["character_id"])


def test_auth_adapter_construction_does_not_open_authorization_storage(
    tmp_path: Path,
) -> None:
    """The adapter creates no database until an authorization operation runs."""
    auth_settings = make_settings(
        application_directory=tmp_path / "app"
    ).eve_auth_settings

    assert not auth_settings.authorization_database_path.exists()

    EveAuthManagerAdapter(settings=auth_settings)

    assert not auth_settings.authorization_database_path.exists()


def test_auth_adapter_looks_up_token_without_exposing_payload(tmp_path: Path) -> None:
    """The protocol adapter exposes only token lookup results."""
    manager = _FakeManager()
    adapter = EveAuthManagerAdapter(
        settings=make_settings(application_directory=tmp_path).eve_auth_settings
    )
    vars(adapter)["_open_manager"] = lambda: manager

    async def scenario() -> None:
        token = await adapter.lookup_token(
            credential_name="eve-link",
            character_id=42,
        )
        assert token == "secret-token"

    asyncio.run(scenario())
    assert manager.calls == [
        {
            "character_id": 42,
            "credential_name": "eve-link",
            "min_seconds": 600,
        }
    ]
    assert isinstance(adapter, AuthBackend)
    assert manager.entered == 1
    assert manager.exited == 1


def test_auth_adapter_exposes_stable_identity(tmp_path: Path) -> None:
    """The cache partition uses identity from the same authorization payload."""
    manager = _FakeManager()
    adapter = EveAuthManagerAdapter(
        settings=make_settings(application_directory=tmp_path).eve_auth_settings
    )
    vars(adapter)["_open_manager"] = lambda: manager

    async def scenario() -> None:
        resolved = await adapter.lookup_authorization(
            credential_name="eve-link", character_id=42
        )
        assert resolved == (
            "12345678-1234-5678-1234-567812345678",
            "secret-token",
        )

    asyncio.run(scenario())
    assert isinstance(adapter, IdentifiedAuthBackend)
    assert manager.entered == 1
    assert manager.exited == 1


def test_auth_adapter_resolves_identity_without_payload(tmp_path: Path) -> None:
    """Credential partition lookup does not refresh an access token."""
    manager = _FakeManager()
    adapter = EveAuthManagerAdapter(
        settings=make_settings(application_directory=tmp_path).eve_auth_settings
    )
    vars(adapter)["_open_manager"] = lambda: manager

    credential_id = asyncio.run(
        adapter.lookup_credential_id(credential_name="eve-link")
    )

    assert credential_id == "12345678-1234-5678-1234-567812345678"
    assert manager.calls == [{"credential_name": "eve-link"}]
    assert manager.entered == 1
    assert manager.exited == 1


def test_auth_adapter_checks_character_in_manager_context(tmp_path: Path) -> None:
    """Authorization checks initialize eve-auth before reading the database."""
    manager = _FakeManager()
    adapter = EveAuthManagerAdapter(
        settings=make_settings(application_directory=tmp_path).eve_auth_settings
    )
    vars(adapter)["_open_manager"] = lambda: manager

    valid = asyncio.run(
        adapter.authorization_valid(
            credential_id="12345678-1234-5678-1234-567812345678",
            character_id=42,
        )
    )

    assert valid is True
    assert manager.entered == 1
    assert manager.exited == 1
