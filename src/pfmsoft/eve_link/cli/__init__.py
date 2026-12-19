"""Reusable eve-link Typer command groups."""

import typer

from .config import app as config_app
from .request import app as request_app
from .rewrite import app as rewrite_app
from .schema import app as schema_app

app = typer.Typer(
    no_args_is_help=True,
    help="A command line interface for interacting with EVE Online's ESI API.",
)

app.add_typer(config_app, name="config")
app.add_typer(request_app)
app.add_typer(schema_app)
app.add_typer(rewrite_app, name="rewrite")
