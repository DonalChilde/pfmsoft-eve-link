# Request Format

The current eve-link CLI and Python API use the same JSON-compatible request
shape. A request identifies an ESI operation and supplies the parameters required
by that operation. `eve-link validate` checks the request against the selected
OpenAPI schema; `eve-link run` validates and executes it.

## Request fields

| Field                | Meaning                                                                                                                                        |
| -------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| `operation_id`       | Required ESI OpenAPI operation ID.                                                                                                             |
| `compatibility_date` | Optional schema date, `null`, or `"latest"`. If omitted, the selected schema default is used.                                                  |
| `user_data`          | Optional string carried through for caller correlation.                                                                                        |
| `path_parameters`    | Values used to fill the operation path.                                                                                                        |
| `query_parameters`   | Query values accepted by the operation schema.                                                                                                 |
| `header_parameters`  | Operation-defined headers. Runtime-owned headers such as `Authorization`, `User-Agent`, `X-Compatibility-Date`, and conditional-cache headers cannot be supplied here. |
| `authorization`      | Optional object containing a stored `credential_name` and `character_id`.                                                                      |
| `request_body`       | Optional JSON body for operations that accept one.                                                                                             |

When an application injects a single schema index without a schema selector,
an explicit compatibility date must match that index. A different or malformed
date returns a schema error before the request is sent. An omitted date, `null`,
or `"latest"` uses the injected index.

Unknown request fields, duplicate JSON object keys, malformed JSON, and invalid
operation parameters are rejected. The schema defines which path, query, header,
and body values are valid. The runtime manages pagination parameters such as
`page`; do not provide them yourself.

## Parameter normalization

Accepted omitted query and header values use schema defaults, including defaults
resolved through local schema references. Supplied values override those defaults.
Header names are matched case-insensitively and emitted once.

For supported serialization styles, arrays use the operation's parameter metadata.
Simple path and header arrays are comma-separated; path array elements are
percent-encoded individually so reserved characters do not become delimiters.
Boolean path, query, and header values use lowercase `true` and `false`.

Supported parameter styles are `simple` for paths and headers, `form` for queries,
and `spaceDelimited` or `pipeDelimited` for non-exploded query arrays. Unimplemented
`matrix`, `label`, and `deepObject` styles, object-valued parameters, and nested
parameter arrays are rejected rather than converted to Python representations.
JSON request bodies may still contain objects and nested arrays when the schema
permits them.

## Examples

A public request with no parameters:

```json
{
  "operation_id": "GetStatus"
}
```

A request with path and query parameters:

```json
{
  "operation_id": "GetMarketsRegionIdHistory",
  "path_parameters": {
    "region_id": 10000002
  },
  "query_parameters": {
    "type_id": 34
  }
}
```

An authenticated request uses a stored credential name and character ID. If the
operation's path also contains a character ID, it must match the authorization:

```json
{
  "operation_id": "GetCharactersCharacterIdAttributes",
  "compatibility_date": "latest",
  "authorization": {
    "credential_name": "My ESI App",
    "character_id": 123456789
  },
  "path_parameters": {
    "character_id": 123456789
  }
}
```

A request with a JSON body and an operation-defined header:

```json
{
  "operation_id": "PostUniverseNames",
  "header_parameters": {
    "accept-language": "es"
  },
  "request_body": [34, 30000142]
}
```

## Batches and results

Use a JSON array or JSONL input for multiple requests. JSONL has one request
object per line. See [Making Requests Via the CLI](./making-requests-cli.md) for
input/output options and examples.

Each result includes an `input_index`, a sanitized request (when available), and
a tagged result such as `success`, `error`, `valid`, `invalid`, or `cache-status`.
Batch results may arrive in completion order; use `input_index` to correlate
results with input records. For programmatic usage, see
[Making Requests Via the API](./making-requests-api.md).

Success receipt and expiry timestamps are UTC ISO 8601 strings, or `null` when
unavailable. The same values appear in CLI output and result archives. A cache
hit retains the original receipt time. Timestamps within ESI response bodies
remain unchanged.
