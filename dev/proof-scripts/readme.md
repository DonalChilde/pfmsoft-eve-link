# Development proof scripts

This directory holds scripts used during development to explore or demonstrate
how parts of this project behave. They are experimental development aids, not
supported CLI commands or authoritative documentation of the application's
current behavior or design.

Proof scripts can be incomplete or out of date after application changes.
Refactoring the application does not require updating a proof script unless it
is still useful. Use the current application code, maintained tests, and
documentation as the source of truth.

This readme should only be updated to revise the general instructions for the proof-scripts directory.

## Running scripts

Run Python scripts from the project root with `uv run` so they use the
project's development environment and settings. For example:

```shell
uv run python dev/proof-scripts/<script-name>.py
```

Check the script itself for any specific arguments or prerequisites.

## Directory layout

Keep executable scripts here or in named script subdirectories. Use
`proof-output/` for files produced by scripts, not for the scripts themselves.

- `tests/` - Tests specific to the proof scripts. Put durable application
  regression tests in the project-level `tests/` directory instead.
- `logging/` - Log files produced by proof scripts.
- `proof-output/` - Generated output, organized into per-script subdirectories.
- `docs/` - Supporting notes, plans, or generated documentation for proof work.

Contents of these subdirectories are ignored by Git, so do not treat local
outputs or notes as shared or durable project documentation.
