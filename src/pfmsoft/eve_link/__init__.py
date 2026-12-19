"""eve-esi-link package.

CLI and library interface for working with EVE Online ESI.

For library usage, EsiLink is the primary entrypoint.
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


from pfmsoft.eve_link.api import EveLink
from pfmsoft.eve_link.auth import AuthBackendError, EveAuthManagerAdapter
from pfmsoft.eve_link.configuration import EveLinkSettings
from pfmsoft.eve_link.errors import EveLinkError, EveLinkJobError
from pfmsoft.eve_link.esi_link import EsiLink, SimpleRequests
from pfmsoft.eve_link.esi_request.models import (
    EsiRequest,
    EsiRequestGroup,
    EsiResponse,
    EsiResponseGroup,
    FailedEsiResponse,
)
from pfmsoft.eve_link.http import (
    CacheBackendError,
    CachedHttpResponse,
    DiskCacheBackend,
    HttpBackendError,
    HttpTransportAdapter,
)
from pfmsoft.eve_link.models import (
    EsiError,
    EsiFailure,
    EsiResult,
    EsiSuccess,
)
from pfmsoft.eve_link.models import EsiRequest as RewriteEsiRequest
from pfmsoft.eve_link.pagination import PaginationError, XPagesCollector
from pfmsoft.eve_link.progress import ProgressSnapshot
from pfmsoft.eve_link.protocols import (
    AuthBackend,
    CacheBackend,
    HttpRequest,
    HttpResponse,
    HttpTransport,
    PaginationBackend,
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
from pfmsoft.eve_link.settings import EsiLinkSettings, get_settings

__all__ = [
    "EsiLink",
    "EsiRequest",
    "EsiRequestGroup",
    "EsiResponse",
    "EsiResponseGroup",
    "EsiSchema",
    "SimpleRequests",
    "FailedEsiResponse",
    "EsiLinkSettings",
    "get_settings",
    "SchemaCacheManager",
    "EveLink",
    "EveLinkSettings",
    "RewriteEsiRequest",
    "EsiError",
    "EsiFailure",
    "EsiResult",
    "EsiSuccess",
    "EveLinkError",
    "EveLinkJobError",
    "ProgressSnapshot",
    "HttpRequest",
    "HttpResponse",
    "HttpTransport",
    "CacheBackend",
    "AuthBackend",
    "PaginationBackend",
    "AuthBackendError",
    "EveAuthManagerAdapter",
    "RuntimeHttpRequest",
    "build_runtime_http_request",
    "SchemaSelection",
    "SchemaSelectionError",
    "select_schema_index",
    "SchemaProvider",
    "SchemaProviderError",
    "CachedHttpResponse",
    "DiskCacheBackend",
    "HttpTransportAdapter",
    "HttpBackendError",
    "CacheBackendError",
    "PaginationError",
    "XPagesCollector",
]
