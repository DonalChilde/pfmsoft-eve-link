# Changelog

<!-- markdownlint-disable MD024 -->
<!-- Release Instructions
    - Change `Unreleased` to the release tag version.
    - Change the formerly unreleased compare address to the values for `compare/_PREVIOUS_TAG_..._RELEASE_TAG_`.
    - Copy and paste insert the release template to be the first changelog entry.
    - Update the _PREVIOUS_TAG_ value for the new Unreleased entry.
-->

<!-- changelog-begin -->

## [Unreleased](https://github.com/DonalChilde/pfmsoft-eve-link/compare/v0.5.1...dev)

### What's Changed

### Added

### Changed

- Require an integer 2xx HTTP status when constructing or decoding `EsiSuccess`.
  Code that supplied a missing, null, or non-success status must provide the
  effective success status instead.
- Expose success and cache-status timestamps as UTC ISO strings instead of
  Python `datetime` objects. Cached responses use the same timestamp format.
  Schema cache check times now return `whenever.Instant`.
- Accept `whenever.Instant` and offset ISO 8601 strings as rate-limit cooldown
  deadlines, in addition to aware `datetime` values. Rate-limit reservation and
  capacity deadlines now use `whenever.Instant`.

### Deprecated

### Removed

### Fixed

- Reject explicit request dates that do not match a directly injected schema
  index instead of silently using the index's date.

### Security

## [0.5.1](https://github.com/DonalChilde/pfmsoft-eve-link/compare/v0.5.0...v0.5.1) - 2026-12-28

### What's Changed

This release adds run result archives and improves schema refresh.

### Added

- Added the opt-in `eve-link run --archive` option to save results in a ZIP file.

### Changed

- Schema refresh now waits one second between fetches to reduce ESI rate limiting.
- HTTP 429 error messages now include the server's `Retry-After` wait when sent.

### Fixed

- Fixed `eve-link schema list` not showing when each schema was fetched. Run
  `eve-link schema refresh` to record the time for existing cached schemas.

## [0.5.0](https://github.com/DonalChilde/pfmsoft-eve-link/compare/v0.4.10...v0.5.0) - 2026-12-22

### What's Changed

This release provides a protocol-based Python API and command-line
workflow for validated, cached, paginated, authenticated, and rate-limited ESI
requests.

### Added

- Added the `EveLink` API, request/result models, jobs, progress snapshots, and
  cancellable single, batch, and async-stream execution.
- Added persistent response caching, schema selection, X-Pages collection,
  conditional revalidation, bounded concurrency, and paced request starts.
- Added shared floating-window rate admission, cooldowns, response-header
  reconciliation, Monolith throttling handling, and authenticated bucket identity.
- Added read-only request cache status checks through `EveLink.cache.check()` and
  `eve-link cache check --from`, with JSON/JSONL support and correlated results.
- Added cache-backed schema refresh, export, documentation, and changelog commands.
- Added runtime cache `status`, `clear`, `expire`, and integrity `check` commands.
- Added the asynchronous `create_eve_link(settings)` factory with deterministic
  ownership and cleanup for its default backends.
- Mounted the reusable eve-sd CLI under `eve-link eve-sd` and exposed composed
  eve-sd settings to embedding applications.

### Changed

- Implemented `run --details` as the opt-in response metadata mode and removed the
  unused `--debug` placeholder; default results no longer include detailed timing.
- Replaced legacy Pydantic and direct transport dependencies with msgspec models,
  protocol adapters, httpx2, and diskcache-oxide.
- Updated the eve-auth minimum to 0.5.1 and added eve-sd 0.6.1 as a runtime
  dependency. Eve-link uses eve-auth's settings-driven service factory and both
  child applications' own settings lifecycle APIs.
- Rebuilt `run`, `validate`, `samples`, `config`, and schema commands around the
  rewrite API with JSON/JSONL streaming, atomic file publication, and shared
  settings-driven backend composition.
- Replaced `configuration.py` with `settings.py`, flattened eve-link's runtime
  settings, and added explicitly coordinated eve-auth/eve-sd initialization and
  opt-in child configuration resets.
- Partitioned authenticated cache entries by credential and character and preserve
  original OpenAPI documents alongside dereferenced schemas.

### Deprecated

### Removed

- Removed legacy `run-group`, UUID group, duplicate rewrite, and nested schema CLI
  command surfaces.

### Fixed

- Rejected unsupported parameter wire encodings instead of sending incorrect
  matrix, label, or object representations.
- Applied local scheduling and retry handling to built-in page requests even
  without persistent rate-limit state.
- Fixed early single-JSON cache-check cancellation to exit with status 130
  without publishing an incomplete output file.
- Preserved accepted-request cancellation results when an input stream fails
  during execution.
- Made facade shutdown cancellation-safe across concurrent callers and ensured
  owned cache cleanup is attempted when transport cleanup fails.
- Fixed array and boolean path/header serialization and resolved referenced
  query/header defaults consistently with request validation.
- Protected job cleanup from repeated cancellation of the caller awaiting
  `cancel()` or `close()`, preserving cancellation results until explicit close.
- Corrected CLI network throughput to count transport attempts, including pages
  and retries, while estimating remaining time from logical request completions.
- Fixed cancellation, backpressure, pagination consistency, cache publication,
  request deadline, and out-of-order batch result handling.
- Fixed HTTP freshness precedence, OpenAPI array query serialization, authenticated
  cooldown identity, and request-body validation for bodyless operations.
- Implemented eager `eve-link --version` reporting for eve-link, eve-auth, and
  eve-sd without resolving application settings.

### Security

## 0.0.0 - _PROJECT_START_DATE_ISO_

### Whats Changed in 0.0.0

This is the start of something....

### Added

- Project Start

<https://keepachangelog.com/en/1.1.0/>

<!-- changelog-end -->
