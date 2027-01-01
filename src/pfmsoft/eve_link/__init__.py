"""eve-link package.

CLI and library interface for working with EVE Online ESI.

For standard library usage, resolve `get_settings()` and await `create_eve_link()`.
Construct `EveLink` directly to inject custom backends.

Dependencies include [eve-auth](https://github.com/DonalChilde/pfmsoft-eve-auth-manager)
for authorization and [eve-sd](https://github.com/DonalChilde/pfmsoft-eve-sd)
for static data. Both provide independently usable CLIs and Python APIs.
"""

from importlib.metadata import version

__project_namespace__ = "pfmsoft"
__author__ = "Chad Lowe"
__email__ = "pfmsoft.dev@gmail.com"
__app_name__ = "pfmsoft-eve-link"
__description__ = "A command line first interface to the Eve Online ESI API"
__version__ = version(__app_name__)
__release__ = __version__
__url__ = "https://github.com/DonalChilde/pfmsoft-eve-link"
__license__ = "MIT"


from pfmsoft.eve_auth_manager.settings import EveAuthManagerSettings
from pfmsoft.eve_sd.settings import EveSDSettings

from pfmsoft.eve_link.api import EveLink, EveLinkCache, EveLinkSchema
from pfmsoft.eve_link.auth import AuthBackendError, EveAuthManagerAdapter
from pfmsoft.eve_link.errors import EveLinkError, EveLinkJobError
from pfmsoft.eve_link.factory import create_eve_link
from pfmsoft.eve_link.http import (
    CacheBackendError,
    CachedHttpResponse,
    DiskCacheBackend,
    HttpBackendError,
    HttpTransportAdapter,
)
from pfmsoft.eve_link.models import (
    CacheCheckStatus,
    EsiCacheStatus,
    EsiError,
    EsiFailure,
    EsiInvalid,
    EsiRequest,
    EsiResult,
    EsiSuccess,
    EsiValid,
)
from pfmsoft.eve_link.pagination import PaginationError, XPagesCollector
from pfmsoft.eve_link.progress import ProgressSnapshot
from pfmsoft.eve_link.protocols import (
    AuthBackend,
    CacheBackend,
    FencedCacheBackend,
    HttpRequest,
    HttpResponse,
    HttpTransport,
    IdentifiedAuthBackend,
    PaginationBackend,
    RateLimitBackend,
)
from pfmsoft.eve_link.rate_limit import (
    PersistentRateLimitState,
    RateLimitCapacityError,
    RateLimitReconciliation,
    RateLimitReservation,
    RateLimitStateError,
)
from pfmsoft.eve_link.request_runtime import (
    RuntimeHttpRequest,
    build_runtime_http_request,
)
from pfmsoft.eve_link.schema.cache import SchemaCacheManager
from pfmsoft.eve_link.schema.models import EsiSchema
from pfmsoft.eve_link.schema_provider import SchemaProvider, SchemaProviderError
from pfmsoft.eve_link.schema_selection import (
    SchemaSelection,
    SchemaSelectionError,
    select_schema_index,
)
from pfmsoft.eve_link.settings import (
    SETTINGS_KEY,
    ApplicationConfig,
    EveLinkSettings,
    get_settings,
    initialize_configuration,
    initialize_settings,
    reset_configuration,
)
from pfmsoft.eve_link.user_agent import build_eve_link_user_agent
from pfmsoft.eve_link.validation import ValidatedSuccess, ValidationFailure

__all__ = [
    "SETTINGS_KEY",
    "ApplicationConfig",
    "AuthBackend",
    "AuthBackendError",
    "CacheBackend",
    "CacheBackendError",
    "CacheCheckStatus",
    "CachedHttpResponse",
    "DiskCacheBackend",
    "EsiCacheStatus",
    "EsiError",
    "EsiFailure",
    "EsiInvalid",
    "EsiRequest",
    "EsiResult",
    "EsiSchema",
    "EsiSuccess",
    "EsiValid",
    "EveAuthManagerAdapter",
    "EveAuthManagerSettings",
    "EveLink",
    "EveLinkCache",
    "EveLinkError",
    "EveLinkJobError",
    "EveLinkSchema",
    "EveLinkSettings",
    "EveSDSettings",
    "FencedCacheBackend",
    "HttpBackendError",
    "HttpRequest",
    "HttpResponse",
    "HttpTransport",
    "HttpTransportAdapter",
    "IdentifiedAuthBackend",
    "PaginationBackend",
    "PaginationError",
    "PersistentRateLimitState",
    "ProgressSnapshot",
    "RateLimitBackend",
    "RateLimitCapacityError",
    "RateLimitReconciliation",
    "RateLimitReservation",
    "RateLimitStateError",
    "RuntimeHttpRequest",
    "SchemaCacheManager",
    "SchemaProvider",
    "SchemaProviderError",
    "SchemaSelection",
    "SchemaSelectionError",
    "ValidatedSuccess",
    "ValidationFailure",
    "XPagesCollector",
    "build_eve_link_user_agent",
    "build_runtime_http_request",
    "create_eve_link",
    "get_settings",
    "initialize_configuration",
    "initialize_settings",
    "reset_configuration",
    "select_schema_index",
]
