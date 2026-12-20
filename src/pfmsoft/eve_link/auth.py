"""eve-auth 0.5.0 adapter behind eve-link authentication protocols."""

from pathlib import Path
from typing import Any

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

        token = payload.get("access_token")
        if not isinstance(token, str) or not token:
            raise AuthBackendError(
                f"eve-auth returned no usable access token for credential "
                f"{credential_name!r} and character {character_id}"
            )
        return token
