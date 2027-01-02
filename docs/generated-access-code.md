# Generated access code

Generate a Python package when an application needs typed access to one ESI
schema version. The package provides request factories, response models, and
validators. Your application still owns request execution and result handling.

## Generate a package

The following POSIX shell commands generate a package from a cached schema:

```shell
eve-link schema list
eve-link schema generate --date 2026-11-19 --to generated --package-name generated_esi
```

Choose a date shown by `schema list`. The generator creates the `generated`
directory if needed, but does not fetch schemas. See
the [CLI reference](./cli-reference.md#schema-commands) for file and stdin
input, receipt timestamps, overwriting, and recovery.

Add the parent directory to Python's import path, or package the generated
directory with your application. For example, run a script in the same working
directory with `PYTHONPATH=generated python example.py`. The generated package
imports eve-link and msgspec, so they must also be available.

## Package layout and metadata

The generated package contains:

- `request_factory`: tag-grouped functions that build `EsiRequest` objects.
- `models`: tag-grouped response types.
- `validation`: tag-grouped validators and `get_validator(operation_id)`.

The package root records `COMPATIBILITY_DATE`, `SCHEMA_RECEIVED_AT`,
`AVAILABLE_LANGUAGES`, `DEFAULT_LANGUAGE`, `DEFAULT_TENANT`, and
`GENERATOR_VERSION`. The receipt timestamp is when the schema was received,
not the time of an ESI response. It is an offset ISO timestamp normalized to
UTC. The generator version records provenance; it does not guarantee
compatibility with other eve-link versions.

The package root also exposes `AcceptLanguage`, a shared `Literal` type for
the schema's supported languages. Request factories use this type for their
`accept_language` argument.

Factories pin every request to the generated compatibility date. They do not
accept an override for that date. Eve-link must have that exact schema available
when it runs the request. A newer cached schema does not replace the pinned
version. Eve-link owns X-Pages page parameters and compatibility-date headers.

## Run a generated request

This example uses one generated package for the batch. It requires the cached
`2026-11-19` schema and network access. It makes a public status request; schema
discovery or retries may make additional requests.

```python
import asyncio

from generated_esi import COMPATIBILITY_DATE
from generated_esi.request_factory.status import get_status
from generated_esi.validation import get_validator
from pfmsoft.eve_link import (
    EsiFailure,
    EsiInvalid,
    EsiRequest,
    EsiSuccess,
    EveLink,
    ValidationFailure,
    create_eve_link,
    get_settings,
)


async def run_batch(client: EveLink, requests: list[EsiRequest]) -> None:
    async with client.run(requests) as job:
        async for result in job.results():
            context = result.request
            correlation = context.get("user_data") if context is not None else None
            print("input", result.input_index, "user_data", correlation)

            if isinstance(result.warnings, list):
                for warning in result.warnings:
                    print("warning:", warning.code)

            if context is None:
                print("request context is unavailable")
            if isinstance(result.result, EsiInvalid):
                print("invalid request:", [error.code for error in result.result.errors])
                continue
            if isinstance(result.result, EsiFailure):
                print("request failed:", result.result.error.code)
                continue
            if not isinstance(result.result, EsiSuccess):
                raise RuntimeError("Unexpected result from run")
            if context is None:
                continue
            if context.get("compatibility_date") != COMPATIBILITY_DATE:
                print("request date does not match this generated package")
                continue

            operation_id = context.get("operation_id")
            if not isinstance(operation_id, str):
                print("request operation is unavailable")
                continue
            try:
                validator = get_validator(operation_id)
            except KeyError:
                print("no validator for this operation")
                continue

            validated = validator(result.result)
            if isinstance(validated, ValidationFailure):
                print("response validation failed:", validated.code, validated.message)
            else:
                print("validated:", type(validated.validated_model).__name__)


async def main() -> None:
    client = await create_eve_link(get_settings())
    async with client:
        await run_batch(client, [get_status(user_data="status-1")])


if __name__ == "__main__":
    asyncio.run(main())
```

The factory-created client owns its transport, cache, and rate-limit resources.
The client and job context managers close their resources. For directly injected
backends, see [resource ownership](./making-requests-api.md#jobs-and-resource-ownership).

Results can arrive out of order. `input_index` identifies the submitted position;
optional `user_data` appears in the submitted request context, not on the result
itself. It can be omitted or unavailable when an input cannot be represented
safely. Do not put secrets in `user_data`. Keep warnings and request context with
the result when your application needs them.

Use factories and validators from **one generated package per batch**. This is
the caller's responsibility. The dynamic lookup checks the operation ID, but it
does not check the package date for you.

## Validate with a specific type

When the operation is known in advance, import its validator directly. Its
success result retains the specific generated model type:

```python
from generated_esi.models.status import GetStatusResponse
from generated_esi.validation.status import validate_get_status
from pfmsoft.eve_link import EsiSuccess, ValidationFailure


def show_players(success: EsiSuccess) -> None:
    result = validate_get_status(success)
    if isinstance(result, ValidationFailure):
        print("response validation failed:", result.code, result.message)
        return
    status: GetStatusResponse = result.validated_model
    print("players:", status.players)
```

Call this function only for a successful `GetStatus` result from the matching
package date. Dynamic `get_validator` lookup instead returns a broader
read-only success interface: its model is typed as `object`. Unknown operation
IDs raise `KeyError`.

Both validator paths accept an `EsiSuccess` and return either
`ValidatedSuccess[T]` or `ValidationFailure`. A validation failure is separate
from an `EsiFailure`: ESI returned a success, but its status or body did not
match the generated schema. Both outcomes retain the original success. The
failure message is sanitized, but the original response can contain sensitive
data; take care when logging it.

## Model and schema limits

Generated object models are frozen msgspec structs. This is shallow
immutability: nested lists and dictionaries can still change. Map-only models
can also be mutable. Optional fields can be `msgspec.UNSET`; null remains
distinct from an omitted field.

Pass raw response data through the generated validator rather than constructing
or decoding generated models directly. For `oneOf` object variants, validation
selects the schema branch and supplies a synthetic tag needed by msgspec.
Serializing the resulting model can include that tag.

The generator rejects unsupported schema features instead of silently
discarding constraints. Some unsupported response shapes are skipped along
with their dependent artifacts; the generated package's module docstring
reports these omissions. Check that report before using the package. Refer to
the matching factory and validator docstrings for each operation's supported
success statuses and shapes.
