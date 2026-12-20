### Caching

The rewrite CLI caches eligible GET responses in the application directory. A
fresh entry can satisfy a later request without contacting ESI; response headers
control freshness and revalidation. Public requests use the public key space.
Identified authenticated requests use separate keys for the stable credential and
character, and a fresh protected hit requires the local authorization to remain
available.

The HTTP response cache and shared rate-limit state use separate local-disk
directories with no size-based eviction. Entries retain bounded expiry. A fresh
cache hit does not require opening rate-limit state. Cache storage failures are
reported rather than silently treated as misses.

X-Pages responses are cached as one complete logical entry using page 1 freshness
metadata. A failed or inconsistent collection is never published as a success.

Rewrite API users may supply their own cache backend. A fenced backend is required
for state-changing requests so target invalidation and stale-worker publication
checks remain atomic.

## Cache commands

The standalone CLI exposes runtime cache administration:

```bash
eve-link cache status
eve-link cache status --json
eve-link cache expire
eve-link cache clear
eve-link cache check
```

Mutation commands default to the rebuildable response cache. Select the rate-limit
store explicitly with `--scope rate-limit`, or both runtime stores with `--scope
all`. Clearing rate-limit state requires confirmation or `--force` because it
forgets coordinated in-flight and window usage:

```bash
eve-link cache clear --scope rate-limit --force
```

Use `--dry-run` to preview a clear. `check --fix` also requires confirmation or
`--force`; stop all processes using the cache before repair. Schema artifacts remain
managed by `eve-link schema`, separate from runtime response and rate-limit state.