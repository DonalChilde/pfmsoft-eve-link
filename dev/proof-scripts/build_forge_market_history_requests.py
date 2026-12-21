"""Build The Forge market-history request batches from the live ESI type list."""

import argparse
import asyncio
import json
from pathlib import Path

import msgspec

from pfmsoft.eve_link import build_eve_link_user_agent
from pfmsoft.eve_link.api import EveLink
from pfmsoft.eve_link.configuration import get_settings
from pfmsoft.eve_link.http import DiskCacheBackend, HttpTransportAdapter
from pfmsoft.eve_link.models import EsiFailure, EsiRequest, EsiSuccess
from pfmsoft.eve_link.pagination import XPagesCollector
from pfmsoft.eve_link.rate_limit import PersistentRateLimitState
from pfmsoft.eve_link.schema_provider import SchemaProvider

THE_FORGE_REGION_ID = 10000002
DEFAULT_COUNT = 2000
DEFAULT_OUTPUT_DIRECTORY = Path("dev/proof-scripts/proof-output/forge-market-history")


class ProofScriptError(Exception):
    """Report an expected proof-script execution failure."""


async def fetch_type_ids(
    *,
    application_directory: Path | None,
    compatibility_date: str,
) -> list[int]:
    """Download the complete Forge type list and return IDs in server order."""
    settings = get_settings(application_directory)
    transport = HttpTransportAdapter(user_agent=build_eve_link_user_agent())
    cache = DiskCacheBackend(directory=settings.application_directory / "http_cache")
    rate_limit = PersistentRateLimitState(
        directory=settings.application_directory / "rate_limit"
    )
    try:
        async with EveLink(
            settings=settings,
            transport=transport,
            cache=cache,
            rate_limit=rate_limit,
            paginator=XPagesCollector(
                transport=transport,
                max_in_flight=settings.scheduler.max_in_flight,
            ),
            schema_provider=SchemaProvider(
                cache_directory=settings.application_directory / "schema_cache"
            ),
        ) as eve_link:
            request = EsiRequest(
                operation_id="GetMarketsRegionIdTypes",
                compatibility_date=compatibility_date,
                path_parameters={"region_id": THE_FORGE_REGION_ID},
            )
            result = await anext(eve_link.run(request).results())
    finally:
        await rate_limit.close()
        await cache.close()
        await transport.close()

    if isinstance(result.result, EsiFailure):
        raise ProofScriptError(
            f"Unable to download Forge market types: {result.result.error.message}"
        )
    if not isinstance(result.result, EsiSuccess):
        raise ProofScriptError("Forge market type request did not return a response")
    data = result.result.data
    if not isinstance(data, list):
        raise TypeError("Forge market type response was not an array")
    if not all(type(type_id) is int for type_id in data):
        raise TypeError("Forge market type response contained a non-integer ID")
    return list(data)


def build_requests(
    type_ids: list[int],
    *,
    compatibility_date: str,
    count: int,
) -> list[dict[str, object]]:
    """Build one market-history request for each selected type ID."""
    if len(type_ids) < count:
        raise ValueError(
            f"Requested {count} types, but ESI returned only {len(type_ids)}"
        )
    return [
        {
            "operation_id": "GetMarketsRegionIdHistory",
            "compatibility_date": compatibility_date,
            "path_parameters": {"region_id": THE_FORGE_REGION_ID},
            "query_parameters": {"type_id": type_id},
        }
        for type_id in type_ids[:count]
    ]


def write_requests(
    requests: list[dict[str, object]],
    *,
    output_directory: Path,
    count: int,
    overwrite: bool,
) -> tuple[Path, Path]:
    """Write one JSON batch and one equivalent JSONL batch."""
    output_directory.mkdir(parents=True, exist_ok=True)
    json_path = output_directory / (f"the-forge-market-history-{count}.request.json")
    jsonl_path = output_directory / (f"the-forge-market-history-{count}.requests.jsonl")
    for destination in (json_path, jsonl_path):
        if destination.exists() and not overwrite:
            raise FileExistsError(
                f"Refusing to overwrite existing output: {destination}"
            )
    json_path.write_text(
        json.dumps(requests, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    jsonl_path.write_text(
        "".join(
            msgspec.json.encode(request).decode("utf-8") + "\n" for request in requests
        ),
        encoding="utf-8",
    )
    return json_path, jsonl_path


async def run(arguments: argparse.Namespace) -> tuple[Path, Path]:
    """Download Forge types and publish the benchmark request files."""
    type_ids = await fetch_type_ids(
        application_directory=arguments.application_directory,
        compatibility_date=arguments.compatibility_date,
    )
    requests = build_requests(
        type_ids,
        compatibility_date=arguments.compatibility_date,
        count=arguments.count,
    )
    return write_requests(
        requests,
        output_directory=arguments.output_directory,
        count=arguments.count,
        overwrite=arguments.overwrite,
    )


def parser() -> argparse.ArgumentParser:
    """Build the proof-script argument parser."""
    argument_parser = argparse.ArgumentParser(
        description=(
            "Download The Forge market types and build market-history benchmark "
            "requests for the first requested number of type IDs."
        )
    )
    argument_parser.add_argument(
        "--application-directory",
        type=Path,
        help="Override eve-link's application data directory.",
    )
    argument_parser.add_argument(
        "--compatibility-date",
        default="latest",
        help="Compatibility date used for both requests (default: latest).",
    )
    argument_parser.add_argument(
        "--count",
        type=int,
        default=DEFAULT_COUNT,
        help=f"Number of type IDs to emit (default: {DEFAULT_COUNT}).",
    )
    argument_parser.add_argument(
        "--output-directory",
        type=Path,
        default=DEFAULT_OUTPUT_DIRECTORY,
        help=f"Output directory (default: {DEFAULT_OUTPUT_DIRECTORY}).",
    )
    argument_parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing generated request files.",
    )
    return argument_parser


def main() -> None:
    """Run the proof script."""
    argument_parser = parser()
    arguments = argument_parser.parse_args()
    if arguments.count <= 0:
        argument_parser.error("--count must be positive")
    try:
        json_path, jsonl_path = asyncio.run(run(arguments))
    except (OSError, ProofScriptError, TypeError, ValueError) as error:
        argument_parser.exit(1, f"Unable to build requests: {error}\n")
    print(f"Wrote {arguments.count} requests to {json_path}")
    print(f"Wrote {arguments.count} requests to {jsonl_path}")


if __name__ == "__main__":
    main()
