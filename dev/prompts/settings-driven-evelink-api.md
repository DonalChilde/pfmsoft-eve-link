# Settings-Driven EveLink API

**Status:** Planning only. No application source changes are authorized by this
prompt yet.

This prompt is the active specification for simplifying default library
construction. It refines the settings propagation and facade construction
requirements in [Project Update](./project-update.md#settings-propagation-retained-requirement).
Unrelated decisions in that prompt remain in force.

## User-approved direction

- `EveLinkSettings` will contain the configuration needed to construct the
  default eve-link services.
- It will include optional nested `EveAuthManagerSettings`. If this value is
  `None`, unauthenticated requests must still be usable.
- `EveAuthManager` is the only authentication provider used by the default
  construction path. It remains a separate project so other applications can
  use it independently.
- A simple public factory will create a ready-to-use `EveLink` from settings.
- Direct `EveLink(...)` construction remains available for callers that need
  to provide or replace individual backends.
- Preserve backend protocols and injectable backends; do not make default
  construction the only way to instantiate the facade.

## Additional direction

- add another pfmsoft family app to eve-link, pfmsoft-eve-sd. The current release is out of date, but the dev release represents the expected api for the next release. This will give us access to Eve static data. we can add the dev branch as a dependency with a pyproject.toml entry for now.
- survey the other pfmsoft apps included in eve-link, and see if they offer the same type of simple public api from a settings object. Note where they don't, as they would then be a refactor target.
- each sub-app owns its user configuration in its config.toml file, eg no need to try to duplicate user config fields in the top level eve link settings object.
- eve-link settings initialization should trigger the initialization of its owned sub apps.
- I imagine that the eve link setttings object should mostly be top level fields, to make integration with user configured settings from config.toml easier.
- see https://github.com/DonalChilde/pfmsoft-namespace-project-template for an example of pfmsoft family app template. the dev branch might be the most current. change the eve-link configuration.py to settings.py to follow more closely the family template.

## Goal

Make the ordinary library path require only resolved settings and a facade:

```python
settings = get_settings()
eve_link = create_eve_link(settings)

async with eve_link:
    job = eve_link.run(request)
    async with job:
        async for result in job.results():
            print(result)
```

The factory should be the single composition path for standard eve-link
backends. The CLI and embedding applications should receive the same defaults;
the CLI may still provide its own input, output, logging, and schema-selection
policies.

## Current implementation facts

- [`EveLinkSettings`](../../src/pfmsoft/eve_link/configuration.py) contains the
  application directory, scheduler settings, and logging settings. It does not
  currently contain nested eve-auth settings.
- `get_settings()` resolves settings without creating files or directories.
  `initialize_nested_configuration()` initializes eve-link and eve-auth and
  currently returns a tuple of their separate settings objects.
- [`EveLink`](../../src/pfmsoft/eve_link/api.py) requires a transport in its
  constructor. Cache, auth, paginator, rate-limit, and schema backends are
  optional and are not created automatically.
- Facade cleanup closes only a transport and cache explicitly marked as owned.
  Persistent rate-limit state needs its own explicit cleanup today.
- The CLI currently constructs the HTTP cache, rate-limit state, paginator,
  authentication adapter, and schema support outside the facade constructor.
  Its auth and rate-limit adapters are initialized lazily.
- `EveAuthManagerAdapter` requires the authorization database path from
  `EveAuthManagerSettings`; the nested configuration initializer already
  obtains this through eve-auth's own settings API.

These are implementation facts, not requirements to preserve the current
construction code.

## Settings model

### Required behavior

- Add a typed optional field to `EveLinkSettings` for the nested
  `EveAuthManagerSettings`, initially proposed as:

  ```python
  eve_auth_settings: EveAuthManagerSettings | None = None
  ```

- `None` is a valid configuration. The default factory must construct a facade
  that can execute public requests without an auth adapter. A request that
  requires authorization without configured eve-auth must fail explicitly
  before sending an unauthorized request.
- When settings are present, pass them to `EveAuthManagerAdapter`; do not
  re-read nested configuration inside each request or silently substitute a
  different database path.
- Settings hold configuration values, not constructed transport, cache,
  rate-limit, or auth backend instances.
- Use `application_directory` as the root for the standard local stores. Derive
  default paths consistently rather than storing duplicate path values unless
  they are intentionally made user-configurable.
- Add other settings fields only when the default factory needs an actual
  user-configurable value. Existing defaults such as HTTP timeout, cache
  retention, and schema directory naming should not be copied into TOML
  without a separate product decision.
- Keep the settings object a resolved snapshot. Changes to files or environment
  variables after resolution do not reconfigure a facade already created from
  it.

### Settings resolution and initialization

- Keep read-only settings resolution distinct from initialization. Do not make
  `get_settings()` create configuration, databases, cache directories, or logs.
- Define how read-only resolution obtains optional nested eve-auth settings:
  missing nested configuration is represented as `None`; malformed existing
  configuration is reported rather than silently treated as disabled auth.
- Update the initializing path to populate the same complete `EveLinkSettings`
  object after calling eve-auth's own initialization API.
- Prefer returning one composed settings object from the public initialization
  path instead of requiring callers to unpack `(EveLinkSettings,
EveAuthManagerSettings)`.
- Preserve eve-auth's ownership of its own configuration schema, templates,
  logging, and storage initialization. Eve-link may coordinate the nested
  directory but must not write or reinterpret eve-auth's configuration itself.
- The standalone CLI still needs to provide eve-auth settings to eve-auth's
  command group. During integration, derive its existing context value from
  `EveLinkSettings.eve_auth_settings` so there is one settings source of truth.

## Default factory

Add a public `create_eve_link(settings: EveLinkSettings) -> EveLink` function,
exported from the package's public API. Keep the factory separate from
`EveLink.__init__`; the latter remains the explicit dependency-injection path.

The factory's default composition should:

| Component             | Default construction                                                                      |
| --------------------- | ----------------------------------------------------------------------------------------- |
| HTTP transport        | `HttpTransportAdapter` with `build_eve_link_user_agent()`                                 |
| HTTP response cache   | `DiskCacheBackend` under `application_directory / "http_cache"`                           |
| Persistent rate limit | `PersistentRateLimitState` under `application_directory / "rate_limit"`                   |
| Schema provider       | `SchemaProvider` under `application_directory / "schema_cache"`                           |
| Pagination            | `XPagesCollector` using the created transport and `scheduler.max_in_flight`               |
| Authentication        | `EveAuthManagerAdapter` when `eve_auth_settings` is not `None`; otherwise no auth backend |

Use the settings object for scheduler behavior and all resolved nested
configuration. Avoid duplicating the component assembly in the CLI.

The factory-created facade must own every backend it creates and close those
resources on facade closure. Backends supplied directly to `EveLink(...)`
remain caller-owned by default. Preserve this distinction; do not start closing
caller-supplied backends implicitly.

### Factory lifecycle decision to settle before implementation

The public factory should return a usable `EveLink` instance, but construction
can open local cache and rate-limit handles while their close methods are
asynchronous. The implementation must therefore provide both:

1. deterministic cleanup when the returned facade is closed; and
2. cleanup of already-created resources if construction fails partway through.

The preferred public usage is the example above, with the facade's async context
manager releasing factory-owned resources. Before implementation, choose the
smallest safe construction mechanism: explicit ownership flags for all factory
resources, a facade-owned async resource stack, or an async context-managed
factory. Do not block on or nest a new event loop merely to clean up partial
construction.

## CLI integration

- Route ordinary CLI request construction through the same default composition
  path as library callers.
- Preserve CLI-only behavior: streamed input/output, progress, selected schema
  files, compatibility-date selection, error presentation, and process exit
  handling.
- If those CLI-specific schema choices cannot fit the public settings-only
  factory, keep a private composition helper that accepts the schema override
  and is also called by `create_eve_link`. Do not duplicate backend wiring.
- Preserve the CLI's lazy behavior where practical. In particular, do not
  initialize the auth database for a public request solely because the facade
  was constructed.
- Make the eve-auth command group receive the same nested settings object that
  the factory uses.

## Implementation phases

1. **Settings contract**
   - Add optional nested eve-auth settings to `EveLinkSettings`.
   - Define read-only resolution behavior for missing, valid, and malformed
     nested auth configuration.
   - Update initialization to return a complete settings object while
     preserving eve-auth's own configuration lifecycle.
   - Update the default configuration, constructors, fixtures, and focused
     settings tests.

2. **Resource ownership**
   - Extend facade-owned cleanup to include the persistent rate-limit backend,
     retaining caller-owned defaults for directly injected backends.
   - Define and test rollback if default backend creation fails partway through.
   - Keep `EveLink` settings snapshot behavior intact.

3. **Factory**
   - Implement and publicly export `create_eve_link(settings)`.
   - Add focused tests for all default backends, optional auth, configured auth,
     path derivation, and cleanup.
   - Verify factory creation does not fetch schemas or make network requests;
     schema initialization remains on first schema-dependent use.

4. **CLI migration**
   - Use the shared composition path for CLI requests while retaining schema and
     streaming options.
   - Update context plumbing so eve-auth commands and request execution use the
     nested settings from the same object.
   - Test public and authenticated CLI requests without changing CLI output or
     exit behavior.

5. **Public documentation**
   - Simplify the API example to show the settings resolver, factory call, and
     job lifecycle.
   - Keep a separate direct-construction example or note for custom backends.
   - Document the `None` auth behavior and factory-owned resource lifecycle.

## Risks and compatibility consequences

- `EveLinkSettings` is a public type used directly in tests and may be used by
  embedding applications. Adding a required field is a source-compatible break
  for callers constructing it manually; adding a default of `None` is safer but
  can represent settings that are intentionally unauthenticated.
- Exposing `EveAuthManagerSettings` directly makes eve-auth's settings type part
  of eve-link's public API. This is convenient and consistent with the approved
  sole-provider decision, but eve-auth settings changes can then affect eve-link
  callers. Revisit this only if the supported integration boundary changes.
- Changing `initialize_nested_configuration()` from a tuple to one
  `EveLinkSettings` object affects current CLI code and tests. Do not leave two
  independently mutable copies of nested settings in the CLI context.
- Eagerly creating persistent backends may create directories or open handles
  even when a facade is never used. Preserve lazy schema fetching and avoid
  unnecessary auth database initialization.
- Adding owned rate-limit cleanup changes facade shutdown behavior for factory
  instances. Ownership defaults for direct construction must remain unchanged.
- The factory's defaults become observable behavior: directory names, user
  agent, timeout, cache policy, scheduler use, and auth omission must be covered
  by tests and documentation.
- A later backend upgrade should normally require changing the factory and
  adapter, not the public request/job API. Keep protocols available for callers
  that need a backend different from the defaults.
- Updating CLI setup may touch auth-manager context integration, schema override
  handling, resource cleanup, fixtures, and documentation. These changes must
  not be folded into unrelated CLI behavior changes.

## Acceptance criteria

- A caller can resolve or initialize one complete `EveLinkSettings` value and
  pass only that value to the default factory.
- A settings object with `eve_auth_settings is None` can run public requests
  and does not attempt to open or initialize eve-auth storage.
- A settings object with eve-auth configuration uses its configured
  authorization database; missing or invalid authorization is reported through
  the existing structured request failure behavior.
- Factory-created transport, response cache, and rate-limit resources are all
  closed on facade exit, including cleanup after jobs stop; caller-provided
  backends passed directly to `EveLink` are not closed by default.
- Construction failure does not leak resources created earlier in the factory.
- Schema fetching remains lazy, pagination and configured scheduling continue
  to work, and existing direct backend injection remains supported.
- CLI request behavior and eve-auth commands continue to work through the
  unified settings object and shared default composition.
- The maintained API guide demonstrates the factory as the simple path and
  direct construction as the customization path.

## Scope boundary

This prompt records a plan only. Do not edit application code until the user
explicitly authorizes implementation. Keep changes scoped to the settings,
default factory, related lifecycle, CLI composition, tests, and directly related
documentation. Do not edit `dev/docs/`.
