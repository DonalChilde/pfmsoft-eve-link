# Rate Limiting

eve-link stores rate-limit state separately from the response cache. Processes
sharing the same compatible local state directory coordinate the same 420/429
cooldowns, schema-defined floating-window buckets, and response-learned groups.
Fresh response-cache hits do not reserve tokens.

Known buckets reserve a worst-case five-token cost before sending. A received
response replaces that reservation with the documented status-class cost or a
valid `X-Ratelimit-Used` value. `X-Ratelimit-Remaining` constrains later admission
for the bucket window, and the ledger reserves five-percent headroom.

Temporary exhaustion waits until the earliest relevant reservation or window
expiry, and cancellation can stop that wait before a send. If a request may have
reached ESI, its uncertain reservation remains for one bucket window plus five
seconds after the attempt deadline.

The built-in X-Pages collector reserves each page, retry, and consistency recheck
separately. Schema and response-observed conflicting groups are reserved
atomically. Once the current schema and response agree, the stale route assignment
is retired for future requests while its existing ledger expires naturally.

A 420 with a valid `X-ErrorLimit-Reset` records a global cooldown. A 429 records
`Retry-After`; without a usable value, the one-minute affected-route fallback is
used. Recognized Monolith 520 throttling labels are also persisted and never enter
the generic 5xx retry path.

The built-in persistent rate-limit and response-cache backends use local disk.
The Python API can use other protocol-compatible backends. Processes coordinate
only when they share compatible persistent rate-limit state; coordination does
not extend to other machines or incompatible diskcache-oxide storage formats.
Custom rate-limit backends must accept cooldown deadlines as aware `datetime`
values, `whenever.Instant` values, or offset ISO 8601 strings.

Scheduler concurrency and pacing are configured in the `[scheduler]` section of
`config.toml` with `max_in_flight` and `starts_per_minute`. These are local
per-facade limits, not claims about ESI capacity. The resolved `EveLinkSettings`
exposes both values as top-level fields. Schema and metadata requests share them
with ordinary operation requests.