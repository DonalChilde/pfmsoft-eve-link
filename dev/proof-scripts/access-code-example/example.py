# /// script
# requires-python = ">=3.15"
# dependencies = ["pfmsoft-eve-link>=0.5.1"]
#
# [tool.uv.sources]
# pfmsoft-eve-link = { path = "../../..", editable = true }
# ///
"""Run public requests with the adjacent generated ESI package.

From the repository root, using the installed development environment:

    uv run --no-sync python dev/proof-scripts/access-code-example/example.py

For a standalone uv script environment, run `uv run --script` with this file.
That command installs dependencies; the dependency header uses this checkout
because the generated API is not yet released. Keep `generated_esi` next to
this script. After release, replace the local source with the released package.

The default application directory is this repository's `dev/app-dir`.
Override it with `--application-directory PATH`. It must already contain the
generated package's compatibility date in its schema cache. The script refuses
to bootstrap or refresh schemas, avoiding unexpected schema downloads.

This example runs three public, non-paginated endpoints: server status,
Tritanium market history in Lonetrek (not The Forge), and name lookup.
The name lookup uses POST but does not change EVE data. No authorized
characters or credentials are needed. Eve-link may retry failed requests.
Its standard client stores response-cache and rate-limit data locally.
"""

import argparse
import asyncio
import sys
from pathlib import Path

from generated_esi import COMPATIBILITY_DATE, AcceptLanguage
from generated_esi.request_factory.market import get_markets_region_id_history
from generated_esi.request_factory.status import get_status
from generated_esi.request_factory.universe import post_universe_names
from generated_esi.validation import get_validator
from generated_esi.validation.status import validate_get_status

from pfmsoft.eve_link import (
    EsiFailure,
    EsiInvalid,
    EsiRequest,
    EsiResult,
    EsiSuccess,
    ValidationFailure,
    create_eve_link,
    get_settings,
)

APPLICATION_DIRECTORY = Path(__file__).resolve().parents[3] / "dev/app-dir"


def build_requests() -> list[EsiRequest]:
    """Build a small batch using only factories from one generated package."""
    language: AcceptLanguage = "en"
    return [
        get_status(accept_language=language, user_data="server-status"),
        get_markets_region_id_history(
            region_id=10000016,
            type_id=34,
            accept_language=language,
            user_data="lonetrek-tritanium-history",
        ),
        post_universe_names(
            request_body=[34, 30000142],
            accept_language=language,
            user_data="item-and-system-names",
        ),
    ]


def show_result(result: EsiResult) -> bool:
    """Validate and summarize one result; return whether it succeeded."""
    context = result.request
    correlation = context.get("user_data") if context is not None else None
    label = f"input {result.input_index} ({correlation})"
    if isinstance(result.warnings, list):
        for warning in result.warnings:
            print(f"{label}: warning {warning.code}", file=sys.stderr)
    if isinstance(result.result, EsiInvalid):
        codes = ", ".join(error.code for error in result.result.errors)
        print(f"{label}: invalid request: {codes}", file=sys.stderr)
        return False
    if isinstance(result.result, EsiFailure):
        error = result.result.error
        print(
            f"{label}: request failed: {error.code}: {error.message}", file=sys.stderr
        )
        return False
    if not isinstance(result.result, EsiSuccess):
        raise TypeError("Unexpected execution result")
    if context is None or context.get("compatibility_date") != COMPATIBILITY_DATE:
        print(f"{label}: missing or mismatched request context", file=sys.stderr)
        return False
    operation_id = context.get("operation_id")
    if not isinstance(operation_id, str):
        print(f"{label}: missing operation ID", file=sys.stderr)
        return False

    # A direct validator preserves the specific generated model type.
    if operation_id == "GetStatus":
        validated_status = validate_get_status(result.result)
        if isinstance(validated_status, ValidationFailure):
            print(
                f"{label}: validation failed: {validated_status.code}: "
                f"{validated_status.message}",
                file=sys.stderr,
            )
            return False
        print(f"{label}: {validated_status.validated_model.players} players online")
        return True

    # Dynamic lookup is useful for mixed batches; its model type is object.
    validated = get_validator(operation_id)(result.result)
    if isinstance(validated, ValidationFailure):
        print(
            f"{label}: validation failed: {validated.code}: {validated.message}",
            file=sys.stderr,
        )
        return False
    model = validated.validated_model
    if isinstance(model, list):
        print(f"{label}: validated {len(model)} records")
    else:
        print(f"{label}: validated {type(model).__name__}")
    return True


async def run_example(*, application_directory: Path) -> int:
    """Run the batch with standard owned backends and an existing schema cache."""
    client = await create_eve_link(get_settings(application_directory))
    async with client:
        if COMPATIBILITY_DATE not in await client.schema.list():
            print(
                f"Schema {COMPATIBILITY_DATE} is missing from {application_directory}. "
                "Populate the schema cache before running this example.",
                file=sys.stderr,
            )
            return 1
        requests = build_requests()
        print(f"Running {len(requests)} public requests pinned to {COMPATIBILITY_DATE}")
        successes = 0
        async with client.run(requests) as job:
            async for result in job.results():
                successes += show_result(result)
        if job.error is not None:
            print(
                f"Batch failed: {job.error.code}: {job.error.message}", file=sys.stderr
            )
            return 1
        print(f"Validated {successes}/{len(requests)} responses")
        return 0 if successes == len(requests) else 1


def main() -> int:
    """Parse local settings and run the public request example."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--application-directory",
        type=Path,
        default=APPLICATION_DIRECTORY,
        help="Existing application directory with the pinned schema cache.",
    )
    arguments = parser.parse_args()
    return asyncio.run(
        run_example(application_directory=arguments.application_directory)
    )


if __name__ == "__main__":
    raise SystemExit(main())
