### Caching

The eve-link CLI caches eligible GET responses in the application directory. A
fresh entry can satisfy a later request without contacting ESI; response headers
control freshness and revalidation. Public requests use the public key space.
Identified authenticated requests use separate keys for the stable credential and
character, and a fresh protected hit requires the local authorization to remain
available.

The HTTP response cache and shared rate-limit state use separate local-disk
directories with no size-based eviction. Entries retain bounded expiry. Fresh
cache hits bypass rate-limit reservations, but the standard factory opens the
rate-limit backend during construction even when requests hit the response cache.
Cache storage failures are reported rather than silently treated as misses.

X-Pages responses are cached as one complete logical entry using page 1 freshness
metadata. A failed or inconsistent collection is never published as a success.

Python API users may supply their own cache backend. A fenced backend is required
for state-changing requests so target invalidation and stale-worker publication
checks remain atomic.

## Cache commands

The standalone CLI exposes runtime cache administration:

```bash
eve-link samples --to ./requests --overwrite
eve-link cache status
eve-link cache status --json
eve-link cache expire
eve-link cache clear
eve-link cache check
eve-link cache check --from ./requests/get-status.request.json
eve-link cache check \
  --from ./requests/market-history-three.requests.jsonl \
  --to ./cache-status.jsonl \
  --overwrite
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

## Reset runtime state after an upgrade

Existing response cache and rate-limit state can be reset for a fresh start.
There is no automatic stored-data migration. First stop every process using the
selected application directory. Do not mix old and new processes against its
shared state.

Clearing rate-limit state discards active reservations, usage windows, and
cooldowns. Wait for the relevant limits to expire, or establish another safe
restart procedure before sending requests. Then preview and confirm the reset,
replacing `APPLICATION_DIRECTORY` with the directory you intend to use:

```bash
eve-link --application-directory APPLICATION_DIRECTORY cache clear --scope all --dry-run
eve-link --application-directory APPLICATION_DIRECTORY cache clear --scope all
```

These commands clear runtime response and rate-limit entries, not schema
artifacts, configuration, or credentials. Select the directory explicitly to
avoid clearing another installation's state. See
[CLI reference](./cli-reference.md) for directory selection.

After clearing the response cache, a check of an eligible request with no matching
entry can return a result like this:

```json
{
  "input_index": 0,
  "request": {
    "operation_id": "GetStatus"
  },
  "result": {
    "status": "cache-status",
    "cache_status": "not-cached"
  }
}
```

When `--from` is supplied, `cache check` inspects the request's logical cache entry
instead of checking database integrity. It uses the same schema selection, request
validation, and parameter normalization as `run`, but does not execute ESI
operations or refresh cached responses. Schema discovery may download metadata
when the schema cache is empty. Use `--schema` with a local OpenAPI document or
prepopulate the schema cache for offline checks. Results retain the standard
correlated envelope.

`cache_status` is one of:

- `fresh`: a matching, usable entry exists and is not stale;
- `expired`: an entry exists but must be fetched or revalidated;
- `not-cached`: the request can be cached, but no matching entry exists;
- `not-cacheable`: the request bypasses response caching, including state-changing,
  cursor, and `from_id` requests.

An `expired` result includes `revalidatable` when validators are available. HTTP
cacheability remains response-driven, so a request that has not executed is
normally `not-cached` rather than `not-cacheable`.

The request-check mode supports the same stream controls as request commands:
`--from`, `--to`, `--input-format`, `--output-format`, `--indent`, `--overwrite`,
and `--quiet`. Use `--date` for a cached compatibility date or `--schema` for a
local OpenAPI document. JSONL remains one complete result per line. The cache check
returns metadata only and never exposes the cached response body.

Cancellation exits with status 130. If a single JSON input is cancelled before
its first result, no output document is emitted or published; an existing output
file remains unchanged.