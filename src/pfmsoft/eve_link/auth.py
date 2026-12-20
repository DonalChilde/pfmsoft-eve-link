"""eve-auth 0.5.0 adapter behind eve-link authentication protocols."""

from pathlib import Path
from typing import Any, cast
from uuid import UUID

from pfmsoft.eve_auth_manager.service import EveAuthManager

from pfmsoft.eve_link.blocking import run_blocking
from pfmsoft.eve_link.errors import EveLinkError


class AuthBackendError(EveLinkError):
    """Report authentication configuration or authorization failure."""


class EveAuthManagerAdapter:
    """Adapt eve-auth payload acquisition to eve-link's async protocol."""

    def __init__(
        self,
        *,
        database_path: str | Path,
        host_identity: Any = None,
    ) -> None:
        """Create eve-auth 0.5.0 service from an application-owned database."""
        self._manager = EveAuthManager(
            database_path,
            host_identity=host_identity,
        )

    async def lookup_token(
        self,
        *,
        credential_name: str,
        character_id: int,
    ) -> str | None:
        """Return a locally usable token without exposing the payload."""
        try:
            payload = await run_blocking(
                "obtaining authorization",
                self._manager.get_authorization_payload,
                character_id=character_id,
                credential_name=credential_name,
                min_seconds=600,
            )
        except Exception as error:
            raise AuthBackendError(
                f"Unable to obtain authorization for credential "
                f"{credential_name!r} and character {character_id}: {error}"
            ) from error

        payload_mapping = cast(dict[object, object], payload)
        token = payload_mapping.get("access_token")
        if not isinstance(token, str) or not token:
            raise AuthBackendError(
                f"eve-auth returned no usable access token for credential "
                f"{credential_name!r} and character {character_id}"
            )
        return token

    async def lookup_authorization(
        self,
        *,
        credential_name: str,
        character_id: int,
    ) -> tuple[str, str] | None:
        """Resolve one payload's stable credential ID and access token."""
        try:
            payload = await run_blocking(
                "obtaining authorization",
                self._manager.get_authorization_payload,
                character_id=character_id,
                credential_name=credential_name,
                min_seconds=600,
            )
        except Exception as error:
            raise AuthBackendError(
                f"Unable to obtain authorization for credential "
                f"{credential_name!r} and character {character_id}: {error}"
            ) from error
        payload_mapping = cast(dict[object, object], payload)
        token = payload_mapping.get("access_token")
        credential_id = payload_mapping.get("credential_id")
        if not isinstance(token, str) or not token:
            raise AuthBackendError(
                f"eve-auth returned no usable access token for credential "
                f"{credential_name!r} and character {character_id}"
            )
        if not isinstance(credential_id, str):
            raise AuthBackendError(
                f"eve-auth returned no usable credential identity for "
                f"{credential_name!r}"
            )
        return credential_id, token

    async def lookup_credential_id(self, *, credential_name: str) -> str | None:
        """Resolve a stored credential ID without requesting a token."""
        try:
            credential = await run_blocking(
                "resolving authorization identity",
                self._manager.get_credential,
                credential_name=credential_name,
            )
        except Exception as error:
            raise AuthBackendError(
                f"Unable to resolve credential identity {credential_name!r}: {error}"
            ) from error
        return str(credential.credential_id)

    async def authorization_valid(
        self, *, credential_id: str, character_id: int
    ) -> bool:
        """Check one stored authorization without refreshing its token."""
        try:
            parsed_id = UUID(credential_id)
            character = await run_blocking(
                "checking authorization",
                self._manager.get_character,
                credential_id=parsed_id,
                character_id=character_id,
            )
        except Exception as error:
            raise AuthBackendError(
                f"Unable to verify authorization for credential "
                f"{credential_id!r} and character {character_id}: {error}"
            ) from error
        return character.character_id == character_id
