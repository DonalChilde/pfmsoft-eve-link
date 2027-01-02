"""Verify generated access code with at most one public ESI status request."""

import asyncio
import importlib
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from pfmsoft.eve_link import EsiSuccess, EveLink, ValidatedSuccess, get_settings
from pfmsoft.eve_link.codegen.generator import generate_package
from pfmsoft.eve_link.codegen.input import resolve_generation_input
from pfmsoft.eve_link.codegen.publication import publish_package
from pfmsoft.eve_link.http import HttpTransportAdapter
from pfmsoft.eve_link.protocols import HttpRequest, HttpResponse
from pfmsoft.eve_link.schema.operation_index import build_operation_index
from pfmsoft.eve_link.user_agent import build_eve_link_user_agent

ROOT = Path(__file__).resolve().parents[3]
DATE = "2026-11-19"


class OneStatusRequest:
    """Prevent retries and any network request outside the public status endpoint."""

    def __init__(self) -> None:
        self.attempts = 0
        self.transport = HttpTransportAdapter(
            timeout_seconds=20, user_agent=build_eve_link_user_agent()
        )

    async def send(self, request: HttpRequest) -> HttpResponse:
        if self.attempts:
            raise RuntimeError("The one-request limit was reached")
        if (
            request.method != "GET"
            or request.url != "https://esi.evetech.net/latest/status"
            or request.headers.get("X-Compatibility-Date") != DATE
        ):
            raise RuntimeError("Unexpected network request")
        if any(name.lower() == "authorization" for name in request.headers):
            raise RuntimeError("The public check must not send credentials")
        self.attempts += 1
        return await self.transport.send(request)

    async def close(self) -> None:
        await self.transport.close()


async def main() -> None:
    matches = list((ROOT / "dev/app-dir/schema_cache").glob(f"schema_{DATE}_*_esi_schema.json"))
    if len(matches) != 1:
        raise RuntimeError("Expected exactly one cached schema for the selected date")
    source = resolve_generation_input(json.loads(matches[0].read_bytes()))
    if source.raw_schema is None:
        raise RuntimeError("Cached raw schema is required")
    generated = generate_package(schema=source, package_name="issue60_live_esi")
    index = build_operation_index(source.raw_schema)

    with TemporaryDirectory(prefix="issue60-live-", dir=ROOT / "dev/tmp") as tmp:
        parent = Path(tmp)
        publish_package(package=generated, parent=parent)
        sys.path.insert(0, str(parent))
        factory = importlib.import_module("issue60_live_esi.request_factory.status")
        validation = importlib.import_module("issue60_live_esi.validation.status")
        settings = get_settings(parent / "settings")
        transport = OneStatusRequest()
        client = EveLink(
            settings=settings,
            transport=transport,
            transport_owned=True,
            schema_index=index,
        )
        async with client, client.run([factory.get_status(user_data="issue60-live")]) as job:
            results = [result async for result in job.results()]
        if len(results) != 1 or not isinstance(results[0].result, EsiSuccess):
            raise RuntimeError(f"Status request did not succeed: {results!r}")
        validated = validation.validate_get_status(results[0].result)
        if not isinstance(validated, ValidatedSuccess):
            raise RuntimeError(f"Status response failed validation: {validated.code}")
        if transport.attempts != 1:
            raise RuntimeError("Expected exactly one HTTP attempt")
        print(f"Validated live GetStatus response against {DATE}; HTTP attempts: {transport.attempts}")


if __name__ == "__main__":
    asyncio.run(main())
