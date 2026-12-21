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
- It will include required nested `EveAuthManagerSettings`. Missing eve-auth
  configuration is resolved from eve-auth's validated defaults; malformed
  existing configuration is reported.
- `EveAuthManager` is the only authentication provider used by the default
  construction path. It remains a separate project so other applications can
  use it independently.
- A simple public factory will create a ready-to-use `EveLink` from settings.
- Direct `EveLink(...)` construction remains available for callers that need
  to provide or replace individual backends.
- Preserve backend protocols and injectable backends; do not make default
  construction the only way to instantiate the facade.

## Additional approved direction

- Add `pfmsoft-eve-sd` to eve-link to provide access to EVE static data. Its
  current published release is not the target API; use the `dev` branch as the
  temporary dependency source until a suitable release is published.
- Survey the other pfmsoft applications composed into eve-link and identify
  whether they offer a settings-to-service API comparable to eve-link's
  planned factory. Missing factories are cross-repository refactor targets, not
  a reason to duplicate their composition logic in eve-link.
- Each sub-application owns the schema and lifecycle of its own `config.toml`.
  Eve-link selects an owned subdirectory and invokes that application's
  settings APIs; it does not copy or reinterpret the sub-application's
  user-editable fields in eve-link's TOML.
- Initializing eve-link settings initializes every owned sub-application in a
  deterministic order and returns one composed settings snapshot.
- Eve-link's resolved settings should expose its own runtime values as
  top-level fields. Nested TOML sections are an input format detail represented
  by an internal configuration model, not the public runtime shape.
- Follow the current `dev` branch of
  [pfmsoft-namespace-project-template](https://github.com/DonalChilde/pfmsoft-namespace-project-template/tree/dev).
  Rename `configuration.py` to `settings.py`; remove rather than retain the old
  module because compatibility shims are not required.
- This remains part of the major project update. Breaking API, import, and CLI
  changes are approved where required, and no compatibility layer is needed.

## Goal

Make the ordinary library path require only resolved settings and a facade:

```python
settings = get_settings()
eve_link = await create_eve_link(settings)

async with eve_link:
    job = eve_link.run(request)
    async with job:
        async for result in job.results():
            print(result)
```

The factory should be the single asynchronous composition path for standard eve-link
backends. The CLI and embedding applications should receive the same defaults;
the CLI may still provide its own input, output, logging, and schema-selection
policies.

The factory is asynchronous because its owned resources include asynchronous
close operations. It must be able to await rollback if composition fails after
one or more resources have already been created.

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
- `pfmsoft-eve-auth-manager` has `get_settings()`, `initialize_app()`, and a
  public service, but the `EveAuthManager` constructor still accepts a database
  path rather than its settings object.
- The `dev` branch of `pfmsoft-eve-sd` has `get_settings()` and
  `initialize_settings()`, but callers manually compose `SdeClient`,
  `SdeDatabase`, or `SdeFileStore` from individual runtime fields. It has no
  settings-only aggregate factory or facade.
- Both sub-applications have embeddable CLI applications and their own settings
  context keys, TOML files, templates, and logging directories.

These are implementation facts, not requirements to preserve the current
construction code.

## Family-application survey

| Application | Current settings lifecycle                           | Settings-only service construction                         | Refactor target                                              |
| ----------- | ---------------------------------------------------- | ---------------------------------------------------------- | ------------------------------------------------------------ |
| eve-link    | `get_settings()` plus nested initialization          | Planned by this prompt                                     | `create_eve_link(settings)`                                  |
| eve-auth    | `get_settings()` and `initialize_app(settings)`      | No; `EveAuthManager` currently takes a database path       | Add a settings-driven service factory in eve-auth            |
| eve-sd      | `get_settings()` and `initialize_settings(settings)` | No; callers select and combine client/storage constructors | Add one or more explicit settings-driven factories in eve-sd |

The missing eve-auth and eve-sd factories are prerequisites owned by their
respective repositories. Eve-link should not add temporary private adapters
that reproduce the missing settings-to-service mappings. It must not
reimplement, reinterpret, or own those applications' persistent configuration
or storage formats.

Before beginning the corresponding eve-link implementation phases, file and
complete the following upstream issues so eve-link can consume settings-driven
public APIs directly. These are proposed issue descriptions, not
already-created issues.

### Proposed issue: eve-auth settings-driven service factory

**Suggested title:** Add a settings-driven factory to the eve-auth public API

**Problem:** Eve-auth provides `get_settings()`, `initialize_app(settings)`, and
`EveAuthManager`, but callers must translate
`settings.authorization_database_path` and other runtime values into the
service constructor themselves. That mapping is already repeated by eve-link
and by documented embedding examples, and it can drift as eve-auth adds
service-level configuration.

**Proposed public API:**

```python
settings = get_settings()
settings = initialize_app(settings)

with create_eve_auth_manager(settings, host_identity=host_identity) as manager:
    ...
```

`create_eve_auth_manager` should be a public, synchronous factory exported from
the package root. It accepts a resolved `EveAuthManagerSettings` and returns an
ordinary `EveAuthManager`; the resulting service retains the existing context
manager and close behavior. The optional `host_identity` remains an embedding
concern accepted by the factory.

**Scope:**

- Map all service configuration through one settings-driven public path.
- Keep settings resolution and initialization side-effect free where already
  defined; the factory must not call `get_settings()` or `initialize_app()`
  again.
- Preserve direct `EveAuthManager(...)` construction for advanced callers.
- Do not open or initialize the SQLite database merely by creating the
  service; retain current lazy/open-on-context-entry behavior.
- Add root-package exports, type annotations, focused tests, and a maintained
  README example.
- Release the change so eve-link can depend on a tagged version rather than
  reproducing the settings-to-service mapping.

**Acceptance criteria:**

- `create_eve_auth_manager(settings)` uses the database path and all future
  service-relevant values from that exact settings snapshot.
- Creating the service has no authorization-database side effects.
- Entering and leaving its context retains existing ownership and cleanup
  behavior.
- A caller can still customize the service through direct construction.
- Tests prove that missing or invalid authorization storage errors occur at
  the same lifecycle point as direct construction, rather than being hidden by
  the factory.

### Proposed issue: eve-sd settings-driven service factories

**Suggested title:** Add settings-driven construction APIs to eve-sd

**Problem:** Eve-sd resolves `EveSDSettings` and initializes its application
resources, but embedding callers must manually select `default_tenant`,
`sde_database_file`, and service URLs before constructing `SdeClient` or
opening `SdeDatabase`. Storage selection is also distinct from creation:
opening an existing managed database, initializing an empty database, and
creating a seeded database intentionally have different semantics.

**Proposed public APIs:**

```python
settings = get_settings()
settings = initialize_settings(settings)

with create_sde_client(settings) as client:
    with open_sde_database(settings) as database:
        ...
```

Also provide an explicit initialization counterpart:

```python
with init_sde_database(settings) as database:
    ...
```

`create_sde_client(settings)` should return an `SdeClient` configured with the
resolved tenant and service settings. `open_sde_database(settings)` should
require and open the existing managed database. `init_sde_database(settings)`
should create an empty managed database with the existing no-clobber
semantics. Any seeded-database convenience API should continue to require an
explicit source and be named separately, rather than overloading automatic
open/create behavior.

**Scope:**

- Export the factories from the eve-sd package root.
- Keep each factory as a narrow mapping from one resolved settings snapshot to
  one existing service or storage operation.
- Do not silently create a database in `open_sde_database()`.
- Do not make `create_sde_client()` download data or initialize the managed
  database.
- Keep direct `SdeClient(...)` and `SdeDatabase.init/open/create(...)`
  construction available for custom paths and tenants.
- Do not add an aggregate facade that owns both a network client and a
  long-lived database unless a separate design issue establishes that lifecycle.
- If eve-sd later adds a default managed file-store path to `EveSDSettings`,
  add settings-driven file-store construction in the same explicit open/init
  style.
- Add root-package exports, type annotations, focused tests, and maintained
  README examples.
- Release the change so eve-link can consume a tagged version without a
  private parallel constructor layer.

**Acceptance criteria:**

- `create_sde_client(settings)` uses the resolved default tenant and service
  URLs from the supplied snapshot.
- `open_sde_database(settings)` opens only the configured managed database and
  preserves tenant validation and missing-database errors.
- `init_sde_database(settings)` refuses to overwrite an existing database and
  uses the configured tenant.
- Factory construction does not initialize configuration, logging, storage,
  downloads, or network requests unless the selected existing constructor
  already explicitly does so.
- Returned resources retain the same caller ownership and context-manager
  behavior as directly constructed resources.

Static data is a separate concern from ESI request execution. Adding eve-sd
must not make the EVE SDE database an implicit eve-link HTTP, cache, schema, or
pagination backend. The first integrated surface is:

- eve-sd as a declared dependency;
- its resolved settings in the composed eve-link settings snapshot;
- initialization and reset coordination through its own APIs;
- its reusable Typer application mounted under `eve-link eve-sd`;
- its version included in eve-link version output;
- public access to the already-resolved `EveSDSettings` so an embedding
  application can construct the desired eve-sd client/database/file store.

An eve-link-level SDE convenience property or facade is out of scope until
eve-sd provides a cohesive settings-driven service boundary.

## Settings model

### Required behavior

- Rename `src/pfmsoft/eve_link/configuration.py` to `settings.py` and update
  every import, test, and maintained documentation reference. Do not retain a
  `configuration` import shim.

- Name the typed model for eve-link's user-editable TOML shape
  `ApplicationConfig`, following the family template. Keep `ApplicationConfig`
  as the TOML input model and `EveLinkSettings` as the resolved runtime model.
  Keep the public runtime settings as a slotted, typed snapshot whose own values
  are mostly top-level, following the template:

  ```python
  @dataclass(slots=True, frozen=True, kw_only=True)
  class EveLinkSettings:
      application_directory: Path
      logging_directory: Path
      max_in_flight: int
      starts_per_minute: int
      log_level: str
      eve_auth_settings: EveAuthManagerSettings
      eve_sd_settings: EveSDSettings
  ```

  The exact field names may be refined during implementation, but code should
  not expose internal `[scheduler]` and `[logging]` TOML models as the primary
  embedding API.

- Add a required typed `EveAuthManagerSettings` value to `EveLinkSettings`.
  Callers constructing settings manually must provide the resolved child
  settings explicitly.

- The default factory always constructs `EveAuthManagerAdapter` from
  `eve_auth_settings`. This is lazy with respect to the authorization database:
  adapter construction must not open or initialize the database.

- Pass the resolved eve-auth settings to `EveAuthManagerAdapter`; do not re-read
  nested configuration inside each request or silently substitute a different
  database path.

- Settings hold configuration values, not constructed transport, cache,
  rate-limit, or auth backend instances.

- Include `EveSDSettings` in the composed settings object. Eve-sd resolves and
  validates its own `config.toml`; eve-link only supplies the explicit
  eve-sd-owned application directory.

- Use `application_directory` as the root for the standard local stores. Derive
  default paths consistently in each owning application rather than copying
  nested user configuration into eve-link.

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
- `get_settings()` always resolves eve-auth settings from its owned
  subdirectory. Missing eve-auth TOML is represented by eve-auth's validated
  defaults without creating files; malformed existing configuration is
  reported.
- `get_settings()` should always resolve eve-sd settings from its owned
  subdirectory. Missing eve-sd TOML is represented by eve-sd's validated
  defaults without creating files.
- Use explicit parent-selected directories for child applications:
  `application_directory / "eve_auth_manager"` and
  `application_directory / "eve_sd"`. Child environment or dotenv selection
  must not redirect an owned child to an unrelated directory.
- Replace `initialize_nested_configuration()` with a single
  `initialize_settings(settings: EveLinkSettings) -> EveLinkSettings` lifecycle.
  It initializes eve-link first, then eve-auth and eve-sd through their own
  public initialization APIs, and finally re-resolves and returns one coherent
  `EveLinkSettings` snapshot.
- Standalone initialization creates the sub-applications' required
  configuration and log directories, but does not initialize authorization
  databases or static-data databases.
- Eve-link initialization creates eve-auth's configuration and logging
  directory, then re-resolves `eve_auth_settings`. Factory construction from a
  read-only snapshot uses the validated in-memory eve-auth defaults without
  creating child configuration or storage.
- Preserve each sub-application's ownership of its configuration schema,
  templates, logging, and storage initialization. Eve-link coordinates
  lifecycle order and directories but never writes a child `config.toml`.
- The standalone CLI must store the composed `EveLinkSettings` under
  eve-link's context key and also store each child settings object under the
  context key expected by that child CLI. These child context values are
  references to `eve_link_settings.eve_auth_settings` and
  `eve_link_settings.eve_sd_settings`, not separately resolved copies.
- Configuration reset remains application-specific. Add a coordinated eve-link
  command that delegates to each child's own reset API only when the child
  reset is explicitly requested; resetting eve-link's `config.toml` must not
  reset child configuration.

## Default factory

Add a public
`async def create_eve_link(settings: EveLinkSettings) -> EveLink` function,
exported from the package's public API. Keep the factory separate from
`EveLink.__init__`; the latter remains the explicit dependency-injection path.

The factory's default composition should:

| Component             | Default construction                                                    |
| --------------------- | ----------------------------------------------------------------------- |
| HTTP transport        | `HttpTransportAdapter` with `build_eve_link_user_agent()`               |
| HTTP response cache   | `DiskCacheBackend` under `application_directory / "http_cache"`         |
| Persistent rate limit | `PersistentRateLimitState` under `application_directory / "rate_limit"` |
| Schema provider       | `SchemaProvider` under `application_directory / "schema_cache"`         |
| Pagination            | `XPagesCollector` using the created transport and `max_in_flight`       |
| Authentication        | `EveAuthManagerAdapter` from the required `eve_auth_settings`           |

Use the settings object for scheduler behavior and all resolved nested
configuration. Avoid duplicating the component assembly in the CLI.

`EveSDSettings` participates in configuration and CLI composition but not this
backend table. The ESI facade does not open an SDE database or create an SDE
client during eve-link construction.

The factory-created facade must own every backend it creates and close those
resources in reverse construction order on facade closure. Construction must
roll back all already-created resources if a later component fails. Backends
supplied directly to `EveLink(...)` remain caller-owned by default. Preserve
this distinction; do not close caller-supplied backends implicitly.

### Factory lifecycle

Use an internal owned-resource collection on `EveLink` or an equivalent
`AsyncExitStack` abstraction. It must provide:

1. deterministic reverse-order cleanup when the facade closes;
1. awaited rollback when asynchronous factory construction fails partway;
1. support for both synchronous and asynchronous backend close methods; and
1. no cleanup of directly injected caller-owned backends.

The public usage is the asynchronous factory example above followed by the
facade's async context manager. Do not block on or nest a new event loop to
clean up partial construction.

## CLI integration

- Route ordinary CLI request construction through the same default composition
  path as library callers.
- Mount the reusable eve-sd Typer app under `eve-link eve-sd` and populate it
  from `settings.eve_sd_settings`. Do not duplicate eve-sd's commands.
- Include both eve-auth and eve-sd package versions in eager
  `eve-link --version` output without resolving settings.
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
- Do not construct an SDE client or open the SDE database merely because the
  CLI starts. Eve-sd commands retain responsibility for selecting and opening
  their requested storage.

## Implementation phases

1. **Dependency and module migration**

   - File the eve-auth and eve-sd API issues above and complete them in those
     projects' `dev` branches before integrating the constructor paths into
     eve-link.
   - Release the upstream APIs and update eve-link's minimum versions when
     suitable tags exist. Any pre-release eve-link development that must use
     an upstream `dev` branch must pin an exact revision rather than depend on
     a moving branch.
   - Add `pfmsoft-eve-sd` from the `dev` branch as a temporary Git dependency
     in `pyproject.toml`, recording the source in uv's source configuration.
   - Verify Python/version constraints and the actual public API before
     implementing against it; update `uv.lock` through the normal approved
     dependency workflow.
   - Before a release, replace the branch dependency with an available released
     version; do not publish eve-link with an unbounded development branch.
   - Rename `configuration.py` to `settings.py` and migrate all imports.

1. **Settings contract**

   - Add required nested eve-auth and eve-sd settings to `EveLinkSettings`.
   - Flatten eve-link's own runtime fields and add resolved eve-sd settings.
   - Define read-only resolution behavior for missing, valid, and malformed
     nested auth configuration.
   - Replace tuple-returning nested initialization with one complete composed
     settings object while preserving each sub-application's lifecycle.
   - Update the default configuration, constructors, fixtures, and focused
     settings tests.

1. **Family application integration**

   - Add eve-sd to package metadata and mount its CLI with the correct settings
     context key.
   - Unify eve-auth/eve-sd context plumbing and version reporting.
   - Add focused embedding tests proving parent directory selection and child
     configuration ownership.
   - Record eve-auth and eve-sd settings-only factory gaps as cross-repository
     prerequisites and verify their released public APIs before composing them;
     do not implement hidden wrappers that become parallel APIs.

1. **Resource ownership**

   - Extend facade-owned cleanup to include the persistent rate-limit backend,
     retaining caller-owned defaults for directly injected backends.
   - Define and test rollback if default backend creation fails partway through.
   - Keep `EveLink` settings snapshot behavior intact.

1. **Factory**

   - Implement and publicly export `await create_eve_link(settings)`.
   - Add focused tests for all default backends, configured auth, lazy
     authorization storage, path derivation, and cleanup.
   - Verify factory creation does not fetch schemas or make network requests;
     schema initialization remains on first schema-dependent use.

1. **CLI migration**

   - Use the shared composition path for CLI requests while retaining schema and
     streaming options.
   - Update context plumbing so eve-auth commands and request execution use the
     nested settings from the same object.
   - Test public and authenticated CLI requests without changing CLI output or
     exit behavior.
   - Test `eve-link eve-sd --help` and representative delegated commands with
     external storage/network dependencies mocked.

1. **Public documentation**

   - Simplify the API example to show the settings resolver, factory call, and
     job lifecycle.
   - Keep a separate direct-construction example or note for custom backends.
   - Document required eve-auth settings, lazy authorization storage,
     factory-owned resource lifecycle,
     sub-application configuration ownership, and settings-based eve-sd access.
   - Update the project overview, installation/dependency notes, API docs, and
     CLI reference for the new module name and mounted commands.

## Risks and compatibility consequences

- `EveLinkSettings` is a public type used directly in tests and may be used by
  embedding applications. Flattening its own runtime fields and adding child
  settings are intentional breaking changes. All runtime values, including
  both child settings objects, are required on the resolved snapshot.
- Exposing `EveAuthManagerSettings` directly makes eve-auth's settings type part
  of eve-link's public API. This is convenient and consistent with the approved
  sole-provider decision, but eve-auth settings changes can then affect eve-link
  callers. Revisit this only if the supported integration boundary changes.
- Replacing `initialize_nested_configuration()` with one
  `EveLinkSettings`-returning initializer affects current CLI code and tests.
  No tuple-returning compatibility wrapper should remain. The Typer context
  must expose the child settings references under their required keys, but must
  not resolve separate copies or allow child values to diverge from the
  composed `EveLinkSettings`.
- Eagerly creating persistent backends may create directories or open handles
  even when a facade is never used. Preserve lazy schema fetching and avoid
  unnecessary auth database initialization.
- The asynchronous factory is a deliberate break from the original synchronous
  example. It makes partial-construction rollback awaitable; no event loop
  should be captured, spawned, or nested to preserve a synchronous signature.
- Adding owned rate-limit cleanup changes facade shutdown behavior for factory
  instances. Ownership defaults for direct construction must remain unchanged.
- The factory's defaults become observable behavior: directory names, user
  agent, timeout, cache policy, scheduler use, and required auth composition
  must be covered by tests and documentation.
- A later backend upgrade should normally require changing the factory and
  adapter, not the public request/job API. Keep protocols available for callers
  that need a backend different from the defaults.
- Updating CLI setup may touch auth-manager context integration, schema override
  handling, resource cleanup, fixtures, and documentation. These changes must
  not be folded into unrelated CLI behavior changes.
- The eve-sd `dev` branch may change before release. Treat its current package
  metadata, Python requirement, settings names, CLI path, and context key as
  pinned integration inputs after dependency resolution; add a release-boundary
  task to replace the Git source.
- Eve-auth and eve-sd currently lack settings-only service factories.
  Duplicating their constructor knowledge inside eve-link would leak their
  internals. Complete and release the upstream factory work before eve-link
  composition; no temporary parallel adapter is part of the plan.
- An eve-sd database can represent substantial local state and is not part of
  eve-link configuration reset. Child reset and database-reset commands must
  remain distinct and delegated to eve-sd.

## Acceptance criteria

- A caller can resolve or initialize one complete `EveLinkSettings` value and
  pass only that value to the default factory.
- Eve-link resolves its own top-level runtime fields from TOML and receives
  child settings without copying the child's user-editable configuration fields.
- Every resolved `EveLinkSettings` value contains valid
  `EveAuthManagerSettings`, including when eve-auth's `config.toml` is absent.
- The default factory always composes the auth adapter from the configured
  authorization database path without opening or initializing that database
  until an authenticated operation needs it. Missing or invalid authorization
  is reported through the existing structured request failure behavior.
- Initialization creates eve-link, eve-auth, and eve-sd configuration/log
  directories through their owning APIs and returns a new coherent settings
  snapshot. No authorization or SDE database is opened by initialization.
- Resolving settings and constructing `EveLink` do not fetch schemas, create
  the SDE database, initialize auth storage, or make network requests.
- Factory-created transport, response cache, and rate-limit resources are all
  closed on facade exit, including cleanup after jobs stop; caller-provided
  backends passed directly to `EveLink` are not closed by default.
- Construction failure does not leak resources created earlier in the factory.
- Schema fetching remains lazy, pagination and configured scheduling continue
  to work, and existing direct backend injection remains supported.
- CLI request behavior and eve-auth commands continue to work through the
  unified settings object and shared default composition; the reusable eve-sd
  CLI is available through eve-link with its own settings object.
- Eve-link version output reports eve-link, eve-auth, and eve-sd versions without
  loading or logging settings.
- The maintained API guide demonstrates the factory as the simple path and
  direct construction as the customization path.
- No `configuration.py` import shim, tuple-returning initializer, independently
  resolved child settings copies, or pre-rewrite public import compatibility
  remains. Child settings references under their required Typer context keys
  are expected.

## Scope boundary

This prompt records a plan only. Do not edit application code until the user
explicitly authorizes implementation. Keep changes scoped to the settings module
and model, sub-application dependency/composition, default factory, related
lifecycle, CLI composition, tests, and directly related documentation. Do not
edit `dev/docs/` or files under `src/pfmsoft/eve_link/snippets/` without
separate explicit permission.
