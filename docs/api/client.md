# Client and jobs

Start with `get_settings()` and await `create_eve_link()` for standard backends,
or construct `EveLink` directly to inject your own. See the
[API usage guide](../making-requests-api.md) for complete workflows.

## Factory and facade

::: pfmsoft.eve_link.create_eve_link

::: pfmsoft.eve_link.EveLink

## Jobs and progress

The returned job exposes a single-consumer result stream. Use it in an async
context manager; closing a job discards undelivered results.

::: pfmsoft.eve_link.api.EveLinkJob

::: pfmsoft.eve_link.ProgressSnapshot

## Facade operation groups

`EveLinkSchema.check()` checks listed cache entries, not schema document contents.
Its generated summary still uses the stale wording "usable"; this does not imply
content validation.

::: pfmsoft.eve_link.EveLinkCache

::: pfmsoft.eve_link.EveLinkSchema

## Invocation errors

Individual request failures arrive as result envelopes. Invocation-level failures
raise `EveLinkJobError` after queued results have been delivered.

::: pfmsoft.eve_link.EveLinkError

::: pfmsoft.eve_link.EveLinkJobError
