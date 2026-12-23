# Concurrent Requests

Independent requests in a single `EveLink` job share the facade's scheduler. The
default permits 10 in-flight requests and starts up to 600 requests per minute.
Sized inputs and async streams both use bounded lookahead, but results are published
in completion order rather than input order.

X-Pages requests first fetch page 1 to discover the count, then collect later pages
in bounded batches. Results are combined in ascending page order. A failed,
cancelled, or inconsistent page cancels outstanding work for that collection and
does not publish a partial aggregate.

Built-in page attempts share the facade's local concurrency, start pacing, and GET
retry handling even when no persistent rate-limit backend is configured.

Schema and metadata fetches share the same scheduler as operation requests.
Different `EveLink` instances and processes do not coordinate the local in-flight
or start-rate limits. Persistent rate-limit state still coordinates applicable
ESI bucket usage and cooldowns among processes sharing the same compatible local
state directory.

Configure local behavior in the `[scheduler]` section of `config.toml` with
`max_in_flight` and `starts_per_minute`; the resolved `EveLinkSettings` exposes
these as top-level fields. Large collections can still require substantial
memory because the complete aggregate is held before publication.