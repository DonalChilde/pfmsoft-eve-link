# Settings and initialization

`get_settings()` resolves configuration without creating files. Use
`initialize_settings()` when initialization is intended. See
[Installation](../installation.md) for application-directory configuration.

## Settings models

::: pfmsoft.eve_link.EveLinkSettings

::: pfmsoft.eve_link.ApplicationConfig

::: pfmsoft.eve_link.SETTINGS_KEY

## Configuration lifecycle

::: pfmsoft.eve_link.get_settings

::: pfmsoft.eve_link.initialize_configuration

::: pfmsoft.eve_link.initialize_settings

::: pfmsoft.eve_link.reset_configuration

## Child application settings

[Eve Auth Manager](https://github.com/DonalChilde/pfmsoft-eve-auth-manager) and
[Eve SD](https://github.com/DonalChilde/pfmsoft-eve-sd) are dependencies with
independently usable CLIs and Python APIs. Eve-link composes their settings
without eagerly opening authorization or static-data databases.

::: pfmsoft.eve_link.EveAuthManagerSettings

::: pfmsoft.eve_link.EveSDSettings

## Host identity

::: pfmsoft.eve_link.build_eve_link_user_agent
