# Eve Link

Eve Link provides a simple, scriptable cli and api to access the Eve Online ESI.

Features:

- Supports authenticated requests
- Exact ESI entity-name lookup through the auth-manager CLI
- Caching
- X-Pages pagination
- Async requests with bounded concurrency
- Shared ESI rate-limit handling
- A pipeable cli
- An Api for use as a library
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
- [Installation](./installation.md)
- [Authentication](./authentication.md)
- [Request format](./requests.md)
- [CLI command reference](./cli-reference.md)
- [Making requests via the CLI](./making-requests-cli.md)
- [Making requests via the API](./making-requests-api.md)
- [Python API reference](./api/api_index.md)
- [Caching](./caching.md)
- [Rate limiting](./rate-limiting.md)
- [Concurrent requests](./concurrent-requests.md)

Eve Link integrates the separately available
[eve-auth-manager](https://github.com/DonalChilde/pfmsoft-eve-auth-manager) and
[eve-sd](https://github.com/DonalChilde/pfmsoft-eve-sd) projects. They each
provide their own Python API and standalone CLI; Eve Link also mounts their
commands as `eve-link auth-manager` and `eve-link eve-sd`. See
[Installation](./installation.md) for details.

## Quick Start

```bash
eve-link schema refresh
eve-link schema list
eve-link samples --to ./sample-requests/
eve-link run --from ./sample-requests/get-status.request.json
```


