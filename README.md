# Eve Link

Eve Link provides a simple, scriptable cli and api to access the Eve Online ESI.

Python 3.15 or newer is required.

Features:

- Supports authenticated requests
- Exact ESI entity-name lookup through the auth-manager CLI
- Caching
- X-Pages pagination
- Async requests and bounded concurrency
- Shared ESI rate-limit handling
- A pipeable CLI
- A Python API for embedded use
- Generated documentation for the ESI schema

## Project Status

Beta. Core functions available.

## Requirements

- Python 3.15+
- uv (recommended)

## Links To More Information

- [ESI Api Explorer](https://developers.eveonline.com/api-explorer)
- [ESI Application Portal](https://developers.eveonline.com/applications)
- [EVE Online 3rd party developer docs](https://developers.eveonline.com/docs/)

## Quick Start

```bash
eve-link schema refresh
eve-link schema list
# Choose a compatibility date from the list before generating schema docs:
eve-link schema doc --date YYYY-MM-DD --to ./schema-docs/esi-api.md
eve-link samples --to ./sample-requests/
eve-link run --from ./sample-requests/get-status.request.json
```

See the [CLI command reference](https://donalchilde.github.io/pfmsoft-eve-link/cli-reference/)
and [Documentation](https://donalchilde.github.io/pfmsoft-eve-link/) for usage,
installation, authentication, and API details.