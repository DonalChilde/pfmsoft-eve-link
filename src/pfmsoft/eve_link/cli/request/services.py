"""Initialize request schemas from explicit files or the application cache."""

from pathlib import Path

import msgspec

from pfmsoft.eve_link.configuration import EveLinkSettings
from pfmsoft.eve_link.protocols import HttpTransport
from pfmsoft.eve_link.schema.operation_index import build_operation_index
from pfmsoft.eve_link.schema_provider import SchemaCacheEmptyError, SchemaProvider
from pfmsoft.eve_link.schema_selection import SchemaSelection


async def select_cli_schemas(
    *,
    settings: EveLinkSettings,
    transport: HttpTransport,
    schema_file: Path | None,
    compatibility_date: str | None,
) -> SchemaSelection:
    """Initialize schemas and restrict selection when the CLI pins a date."""
    if schema_file is not None:
        document = msgspec.json.decode(schema_file.read_bytes())
        index = build_operation_index(document)
        selection = SchemaSelection(
            available_dates=(index.compatibility_date,),
            loader=lambda _: document,
        )
    else:
        provider = SchemaProvider(
            cache_directory=settings.application_directory / "schema_cache"
        )
        try:
            selection = await provider.initialize()
        except SchemaCacheEmptyError:
            await provider.refresh(transport)
            selection = await provider.initialize()

    if compatibility_date is None:
        return selection
    index = selection.select(compatibility_date)
    return SchemaSelection(
        available_dates=(index.compatibility_date,),
        loader=lambda _: index.schema_document,
    )
