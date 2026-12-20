### Caching

The rewrite CLI caches eligible unauthenticated GET responses in the application
directory. A fresh entry can satisfy a later request without contacting ESI;
response headers control freshness and revalidation. Authenticated requests
currently bypass the response cache until credential-separated keys are implemented.

The HTTP response cache and shared rate-limit state use separate local-disk
directories. A fresh cache hit does not require opening rate-limit state. Cache
storage failures are reported rather than silently treated as misses.

Rewrite API users may supply their own cache backend. Full cache-key and
authenticated-caching support remain in progress.