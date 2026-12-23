# Python API reference

The `pfmsoft.eve_link` package exports the supported library API. The
[API usage guide](../making-requests-api.md) covers factory construction,
request jobs, progress, and resource ownership. Use the module reference below
for exported classes, models, settings helpers, protocols, and backend types.

## Find a reference

- [Client and jobs](client.md): construct the facade, execute requests, consume
  results, inspect progress, and handle invocation errors.
- [Requests and results](models.md): submitted requests, result envelopes, cache
  status, and transport-neutral request and response types.
- [Settings and initialization](settings.md): resolve configuration and initialize
  or reset settings for eve-link and its child applications.
- [Backend protocols](protocols.md): interfaces for custom HTTP, cache,
  authentication, pagination, and rate-limit implementations.
- [Built-in backends](backends.md): standard adapters, persistence, pagination,
  and their errors.
- [Schemas](schemas.md): cached schema storage, refresh, and compatibility-date
  selection.

```python
from pfmsoft.eve_link import EveLink, EsiRequest, create_eve_link, get_settings
```

Reference pages show members defined by each object, not inherited implementation
details. Parameters, returns, and attributes use lists instead of tables.
