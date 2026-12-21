# Making Requests Via The CLI

`run` sends requests to ESI, applies shared rate-limit admission, and uses persistent
response caching for eligible public and authenticated GET requests. Authenticated
entries are partitioned by credential and character identity.

`run` and `validate` use cached schemas, refreshing the schema cache on first
use. Supply `--schema PATH` to use a local OpenAPI schema, or
`--date YYYY-MM-DD` to restrict the batch to one cached compatibility date.
Without either option, requests can select explicit dates. Requests using the
default or `latest` share the schema snapshot selected when the batch starts.

To make a single request, you might run
```bash
eve-link run --from ./status.request.json
```
The result is a correlated envelope, for example:
```json
{"input_index": 0, "request": {"operation_id": "GetStatus"}, "result": {"status": "success", "data": {"players": 25236}}}
```
Because no schema was specified, the most recent cached schema was used. You should update the cached schemas when new ones come available.

You can also pipe JSON into the command. Stdin and filenames without a `.json` or
`.jsonl` extension require an explicit input format:
```bash
cat ./status.request.json | eve-link run --input-format json
```

This can be useful when integrating with other scripts.

output can also be saved to a file, or piped
```bash
cat ./status.request.json | eve-link run --input-format json --to ./status-response.json
# or
cat ./status.request.json | eve-link run --input-format json | foo-do-something
```

`run` and `validate` refuse to overwrite an existing output unless `--overwrite`
is specified. They never replace their input file, including through symbolic or
hard links. On Unix, output files are restricted to the owner; on other platforms,
access follows the platform and destination directory controls.
Both commands stream JSON and JSONL input and results. An explicit `--input-format`
overrides the input filename extension; an explicit `--output-format` overrides the
output extension.

On Ctrl-C, both commands cancel accepted work, write available completed and
cancelled results, and exit with status 130. Finalized file output is published
atomically; an output failure leaves the existing destination unchanged.
`run` displays live progress only when stderr is a terminal. `--quiet` suppresses
progress and informational messages, but not errors or warnings.

Use `--details` to add response timing and safe header metadata to successful
results. Normal output omits the `details` object.
```bash
eve-link run --from ./status.request.json --details --indent 2
```

Multiple requests use a JSON array. `EveLink.run` returns one correlated result per
request in completion order; callers should use `input_index` to restore input
order when needed.

An example batch
```bash
eve-link run --from ./languages.request-array.json --indent 2
```
