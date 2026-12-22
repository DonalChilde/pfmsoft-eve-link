"""Adapt eve-auth settings-driven manager operations to eve-link protocols."""

from collections.abc import Sequence
from copy import deepcopy
from uuid import UUID

from pfmsoft.eve_auth_manager import create_eve_auth_manager
from pfmsoft.eve_auth_manager.models import (
    AuthCredential,
    AuthorizedCharacter,
    AuthorizedDict,
)
from pfmsoft.eve_auth_manager.service import EveAuthManager
from pfmsoft.eve_auth_manager.settings import EveAuthManagerSettings
from pfmsoft.eve_auth_manager.snippets.user_agent import HostIdentity

from pfmsoft.eve_link.blocking import run_blocking
from pfmsoft.eve_link.errors import EveLinkError


class AuthBackendError(EveLinkError):
    """Report authentication configuration or authorization failure."""


class EveAuthManagerAdapter:
    """Adapt eve-auth payload acquisition to eve-link's async protocol."""

    def __init__(
        self,
        *,
        settings: EveAuthManagerSettings,
        host_identity: Sequence[HostIdentity] | None = None,
    ) -> None:
        """Create an adapter from a resolved eve-auth settings snapshot."""
        self._settings = deepcopy(settings)
        self._host_identity = host_identity

    def _open_manager(self) -> EveAuthManager:
        """Create one independently owned eve-auth manager context."""
        return create_eve_auth_manager(
            self._settings,
            host_identity=self._host_identity,
        )

    async def lookup_token(
        self,
        *,
        credential_name: str,
        character_id: int,
    ) -> str | None:
        """Obtain an access token, refreshing through eve-auth when necessary.

        Requests at least 600 seconds of remaining validity. Opens and closes an
        eve-auth manager for the lookup. Raises `AuthBackendError` on acquisition
        failure or a missing token; the full authorization payload is not returned.
        """
        try:

            def get_payload() -> AuthorizedDict:
                with self._open_manager() as manager:
                    return manager.get_authorization_payload(
                        character_id=character_id,
                        credential_name=credential_name,
                        min_seconds=600,
                    )

            payload = await run_blocking(
                "obtaining authorization",
                get_payload,
            )
        except Exception as error:
            raise AuthBackendError(
                f"Unable to obtain authorization for credential "
                f"{credential_name!r} and character {character_id}: {error}"
            ) from error

        token = payload.get("access_token")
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
        """Obtain a stable credential ID and token, refreshing when necessary.

        Uses the same 600-second minimum validity as `lookup_token`. Raises
        `AuthBackendError` on acquisition failure or an invalid identity or token.
        """
        try:

            def get_payload() -> AuthorizedDict:
                with self._open_manager() as manager:
                    return manager.get_authorization_payload(
                        character_id=character_id,
                        credential_name=credential_name,
                        min_seconds=600,
                    )

            payload = await run_blocking(
                "obtaining authorization",
                get_payload,
            )
        except Exception as error:
            raise AuthBackendError(
                f"Unable to obtain authorization for credential "
                f"{credential_name!r} and character {character_id}: {error}"
            ) from error
        token = payload.get("access_token")
        credential_id = payload.get("credential_id")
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

            def get_credential() -> AuthCredential:
                with self._open_manager() as manager:
                    return manager.get_credential(credential_name=credential_name)

            credential = await run_blocking(
                "resolving authorization identity",
                get_credential,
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

            def get_character() -> AuthorizedCharacter:
                with self._open_manager() as manager:
                    return manager.get_character(
                        credential_id=parsed_id,
                        character_id=character_id,
                    )

            character = await run_blocking(
                "checking authorization",
                get_character,
            )
        except Exception as error:
            raise AuthBackendError(
                f"Unable to verify authorization for credential "
                f"{credential_id!r} and character {character_id}: {error}"
            ) from error
        return character.character_id == character_id
