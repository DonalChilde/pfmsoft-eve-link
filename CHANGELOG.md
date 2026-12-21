# Changelog

<!-- markdownlint-disable MD024 -->
<!-- Release Instructions
    - Change `Unreleased` to the release tag version.
    - Change the formerly unreleased compare address to the values for `compare/_PREVIOUS_TAG_..._RELEASE_TAG_`.
    - Copy and paste insert the release template to be the first changelog entry.
    - Update the _PREVIOUS_TAG_ value for the new Unreleased entry.
-->

<!-- changelog-begin -->

## [Unreleased](https://github.com/DonalChilde/pfmsoft-eve-link/compare/v0.4.10...dev)

### What's Changed

The unreleased rewrite provides a protocol-based Python API and command-line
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

### Changed

- Implemented `run --details` as the opt-in response metadata mode and removed the
  unused `--debug` placeholder; default results no longer include detailed timing.
- Replaced legacy Pydantic and direct transport dependencies with msgspec models,
  protocol adapters, httpx2, and diskcache-oxide.
- Updated the eve-auth minimum to 0.5.1 and added eve-sd 0.6.1 as a runtime
  dependency, providing the released settings-driven service APIs.
- Rebuilt `run`, `validate`, `samples`, `config`, and schema commands around the
  rewrite API with JSON/JSONL streaming and atomic file publication.
- Partitioned authenticated cache entries by credential and character and preserve
  original OpenAPI documents alongside dereferenced schemas.

### Deprecated

### Removed

- Removed legacy `run-group`, UUID group, duplicate rewrite, and nested schema CLI
  command surfaces.

### Fixed

- Fixed cancellation, backpressure, pagination consistency, cache publication,
  request deadline, and out-of-order batch result handling.
- Fixed HTTP freshness precedence, OpenAPI array query serialization, authenticated
  cooldown identity, and request-body validation for bodyless operations.
- Implemented the advertised root `eve-link --version` option.

### Security

## 0.0.0 - _PROJECT_START_DATE_ISO_

### Whats Changed in 0.0.0

This is the start of something....

### Added

- Project Start

<https://keepachangelog.com/en/1.1.0/>

<!-- changelog-end -->
