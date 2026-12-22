# Installation

eve-link requires Python 3.15 or newer.

## From pypi

```bash
# Add eve-link to a project.
uv add pfmsoft-eve-link
```

```bash
# Run without adding it to a project.
uvx --from pfmsoft-eve-link eve-link --help
```

## From source

```bash
git clone https://github.com/DonalChilde/pfmsoft-eve-link
cd pfmsoft-eve-link
uv sync
uv run eve-link --help
```

`uv sync` creates the project environment and installs the application and
development dependencies. The repository's supported Python version is declared
in `pyproject.toml`.

Eve Link installs two separate runtime dependencies:

- [pfmsoft-eve-auth-manager](https://github.com/DonalChilde/pfmsoft-eve-auth-manager)
  (`>=0.5.1`) provides credential storage, token management, and authorization.
- [pfmsoft-eve-sd](https://github.com/DonalChilde/pfmsoft-eve-sd) (`>=0.6.1`)
  provides EVE static-data APIs and storage.

Both projects are also usable independently. Add either package directly to a
project with `uv add pfmsoft-eve-auth-manager` or `uv add pfmsoft-eve-sd` to use
its Python API, and consult its repository for standalone setup and CLI
workflows. When installed with Eve Link, their command applications are also
available as `eve-link auth-manager` and `eve-link eve-sd` (or as the standalone
`eve-auth` and `eve-sd` commands in the environment). Eve Link initializes
configuration and logging through each dependency, but does not create an
authorization or static-data database merely by starting.

## Run directly from GitHub with uv (no clone)

Run once:

```bash
uvx --from git+https://github.com/DonalChilde/pfmsoft-eve-link eve-link --help
```

Install as a uv-managed tool:

```bash
uv tool install git+https://github.com/DonalChilde/pfmsoft-eve-link
eve-link --help
```

## Add as a dependency to a script

Add pfmsoft-eve-link as an inline script dependency:

- [PEP 723](https://peps.python.org/pep-0723)
- [PYPA Specification](https://packaging.python.org/en/latest/specifications/inline-script-metadata/#inline-script-metadata)

```bash
uv init --script ./example.py
uv add pfmsoft-eve-link --script ./example.py
```

Results in:

```python
# /// script
# requires-python = ">=3.15"
# dependencies = [
#     "pfmsoft-eve-link",
# ]
# ///


def main() -> None:
    print("Hello from example.py!")


if __name__ == "__main__":
    main()
```

This script can be run (with automatic dependency management) by:

```bash
# https://docs.astral.sh/uv/guides/scripts/#running-scripts
uv run ./example.py
```
