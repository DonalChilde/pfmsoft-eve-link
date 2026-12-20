"""Tests for eve-link authentication protocol adapter."""

import asyncio
from pathlib import Path

from pfmsoft.eve_link.auth import EveAuthManagerAdapter
from pfmsoft.eve_link.protocols import AuthBackend, IdentifiedAuthBackend


class _FakeManager:
    def __init__(self) -> None:
        self.calls: list[dict[str, object]] = []

    def get_authorization_payload(self, **kwargs: object) -> dict[str, object]:
        self.calls.append(kwargs)
        return {
            "credential_id": "12345678-1234-5678-1234-567812345678",
            "character_id": kwargs["character_id"],
            "access_token": "secret-token",
            "expires_in": 3600,
        }


def test_auth_adapter_looks_up_token_without_exposing_payload(tmp_path: Path) -> None:
    """The protocol adapter exposes only token lookup results."""
    manager = _FakeManager()
    adapter = EveAuthManagerAdapter(database_path=tmp_path / "auth.sqlite")
    adapter._manager = manager  # type: ignore[assignment]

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


def test_auth_adapter_exposes_stable_identity(tmp_path: Path) -> None:
    """The cache partition uses identity from the same authorization payload."""
    manager = _FakeManager()
    adapter = EveAuthManagerAdapter(database_path=tmp_path / "auth.sqlite")
    adapter._manager = manager  # type: ignore[assignment]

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
