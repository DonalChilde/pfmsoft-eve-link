"""Initialize request schemas from explicit files or the application cache."""

from pathlib import Path

import msgspec

from pfmsoft.eve_link.protocols import HttpTransport
from pfmsoft.eve_link.schema.operation_index import build_operation_index
from pfmsoft.eve_link.schema_provider import (
    SchemaCacheEmptyError,
    SchemaProvider,
)
from pfmsoft.eve_link.schema_selection import SchemaSelection


async def select_cli_schemas(
    *,
    transport: HttpTransport,
    schema_provider: SchemaProvider,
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
        try:
            selection = await schema_provider.initialize()
        except SchemaCacheEmptyError:
            await schema_provider.refresh(transport)
            selection = await schema_provider.initialize()

    if compatibility_date is None:
        return selection
    index = selection.select(compatibility_date)
    return SchemaSelection(
        available_dates=(index.compatibility_date,),
        loader=lambda _: index.schema_document,
    )
