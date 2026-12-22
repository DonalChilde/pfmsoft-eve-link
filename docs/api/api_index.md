# Python API reference

The `pfmsoft.eve_link` package exports the supported library API. The
[API usage guide](../making-requests-api.md) covers factory construction,
request jobs, progress, and resource ownership. Use the module reference below
for exported classes, models, settings helpers, protocols, and backend types.

**Schema check clarification:** `EveLinkSchema.check()` reports whether
`schema.list()` finds recognized cached schema filenames. It does not open or
validate schema document contents. The generated member summary below still
uses a stale source docstring that calls the cache “usable”; do not interpret
that wording as content validation.

```python
from pfmsoft.eve_link import EveLink, EsiRequest, create_eve_link, get_settings
```

::: pfmsoft.eve_link
    options:
      members: true
      show_source: false