# Schemas

`SchemaCacheManager.compatibility_dates_checked_at()` returns a
`whenever.Instant`, or `None` when the cache has not recorded a check. It no
longer returns a Python `datetime`.

The default facade loads cached ESI schemas and pins compatibility dates for
request jobs. See [Schema commands](../cli-reference.md#schema-commands) for
the corresponding CLI commands.

## Schema model and storage

::: pfmsoft.eve_link.EsiSchema

::: pfmsoft.eve_link.SchemaCacheManager

## Schema provider

::: pfmsoft.eve_link.SchemaProvider

::: pfmsoft.eve_link.SchemaProviderError

## Compatibility-date selection

::: pfmsoft.eve_link.SchemaSelection

::: pfmsoft.eve_link.select_schema_index

::: pfmsoft.eve_link.SchemaSelectionError
