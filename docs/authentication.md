# Authentication

Authenticated ESI requests use an EVE Online application credential and a locally
authorized character. The `auth-manager` command group stores credentials and
tokens; eve-link resolves them when a request needs authorization.

## Register an ESI application

1. Sign in at the [EVE Developers portal](https://developers.eveonline.com/applications).
2. Create or select an ESI application and grant the scopes required by the
   operations you intend to call. Prefer the minimum required scopes.
3. Save the credential JSON provided by the portal as a local file.

The credential file uses the field names below:

```json
{
  "name": "My ESI App",
  "description": "Optional human-readable description",
  "clientId": "your_client_id",
  "clientSecret": "your_client_secret",
  "callbackUrl": "http://localhost:8080/callback",
  "scopes": ["scope1", "scope2"]
}
```

Keep this file private. It contains the application's client secret.

## Store the credential and authorize a character

Add the credential and list stored credentials:

```bash
eve-link auth-manager credentials add --from ./my-credentials.json
eve-link auth-manager credentials list
```

The `name` in the credential JSON is its credential name. To find a character
ID, use the auth-manager name lookup utility. It searches exact names,
case-insensitively, and may return other entity types as well:

```bash
eve-link auth-manager util name-lookup --name "My Cool Name"
```

Authorize the character using the credential name and numeric character ID. The
command opens a browser for the EVE authorization flow unless browser auto-open
is disabled or unavailable:

```bash
eve-link auth-manager characters add \
  --character-id 123456789 \
  --credential-name "My ESI App"
eve-link auth-manager characters list --credential-name "My ESI App"
```

Use `eve-link auth-manager characters add --help` for options such as explicit
credential IDs, browser behavior, and timeout.

## Use authorization in a request

The request uses the credential **name**, not the credential ID. The authorized
character ID must match any character ID in the operation's path parameters:

```json
{
  "operation_id": "GetCharactersCharacterIdAttributes",
  "authorization": {
    "credential_name": "My ESI App",
    "character_id": 123456789
  },
  "path_parameters": {
    "character_id": 123456789
  }
}
```

The credential must include the scope required by the operation. For example,
`GetCharactersCharacterIdAttributes` requires `esi-skills.read_skills.v1`.

Access tokens are managed by eve-auth and are not included in eve-link results.
When a request needs a token, the adapter asks eve-auth for one with at least
600 seconds of remaining validity; eve-auth may refresh the token to meet that
threshold. A fresh authenticated cache hit still verifies that the local
authorization is available, but does not need to retrieve or refresh a token.
For identified auth backends, eve-link partitions protected cache and rate-limit
state by credential and character.

See [Making Requests Via the CLI](./making-requests-cli.md) and the
[CLI reference](./cli-reference.md#authentication-manager) for related commands.