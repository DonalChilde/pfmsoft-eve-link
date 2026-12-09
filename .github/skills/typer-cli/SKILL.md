---
name: typer-cli
description: "Build or revise a reusable Typer CLI. Use for CLI structure, command groups, options, shared settings, logging, output, error handling, progress, and CLI tests."
---

# Typer CLI

Adapt these patterns to the host project's package layout, settings, logging,
output requirements, and existing conventions.

## Structure

- Place Typer code in the project's `cli` package. Compose and export a reusable
  command app from `cli/__init__.py`.
- Define the standalone entry-point app in `cli/main_typer.py` and add the
  reusable app to it. Configure the project's console script to reference the
  standalone app.
- Define related commands in focused modules, compose command groups with
  `app.add_typer`, and keep commands thin adapters over the public API.
- Use typed functions and `Annotated[..., typer.Option(...)]` for named options.
  Follow the host project's type-hint, documentation, and formatting conventions.
- Reuse the host project's settings, defaults, and shared helpers instead of
  duplicating constants or application logic in command handlers.
- Initialize settings and logging in the standalone entry point's root Typer
  callback, storing settings in `ctx.obj` under the project's settings key.
  Do not perform that initialization in the reusable app: an embedding host owns
  logging and provides the settings through its context object. Subcommands
  should retrieve those settings through a shared context helper when available.

## Common interface idioms

Prefer these conventional option names and behaviors so commands feel
consistent within and across projects. Use only those that apply.

| Idiom                   | Meaning                                                                                                          |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------- |
| `--from PATH`           | Input source (file or directory). Accept `-` for stdin when the input is a stream.                               |
| `--to PATH`             | Output destination (file or directory). Accept `-` for stdout when the output is a stream.                       |
| `--plain`               | Disable terminal styling and emit unstyled output.                                                               |
| `--overwrite`           | Allow replacing an existing destination. Without it, refuse to clobber and exit nonzero with a clear message.    |
| `--quiet` / `-q`        | Suppress progress and informational chatter on stderr. Never suppress results or errors.                         |
| `--indent N` | Indentation for structured (typically JSON) output; default `2`. Allow a compact form (for example `0` or a negative value, per the serializer) for machine-oriented pipelines. |
| `--dry-run` / `--apply` | Preview a destructive or state-changing operation; make preview the default when the project requires it.        |
| `--verbose` / `-v`      | Increase diagnostic detail, typically by raising log verbosity.                                                  |
| `--force`               | Bypass a safety check other than overwriting, such as confirmation prompts. Keep it distinct from `--overwrite`. |

- Name options by intent (`--from`, `--to`) rather than by implementation
  (`--input-file`). Because `from` is a Python keyword, bind it with an explicit
  option name, e.g. `source: Annotated[Path, typer.Option("--from")]`.
- Treat `-` consistently: `--from -` reads stdin and `--to -` writes stdout.
  Open these through a single helper so commands do not special-case them.
  When stdout carries data, all progress and diagnostics must go to stderr.
- Default an omitted `--to` to stdout only for stream outputs; for directory
  outputs, require the option or use a documented project default.
- Validate destinations before doing expensive work: check existence against
  `--overwrite`, and create parent directories only when that is the documented
  behavior.
- Write file outputs atomically where practical (write to a temporary sibling,
  then replace), so a failed run does not leave a partial destination.
- Keep flag meanings stable across commands; do not reuse an idiom's name for a
  different behavior.
- Apply `--indent` in the shared output helper rather than per command, so every
  structured-output command formats consistently. Document how the compact form
  is selected.

## Output and errors

- Follow the host project's output format; keep progress and diagnostics on
  stderr when stdout is intended for results or pipelines.
- Rich is often used to style terminal output. When a CLI provides `--plain`,
  disable Rich styling and emit unstyled output.
- When a `--quiet` option is provided, suppress progress, not errors or results.
- Report expected operation failures on stderr with a nonzero exit.
  Do not hide unexpected failures or emit success-shaped output on failure.
- Close owned resources, using context managers where supported.
- Preserve the safety guarantees of underlying operations. For destructive
  commands, follow the project's confirmation and preview requirements.

## Tests

- Follow the host project's test layout and use Typer's `CliRunner`. Isolate
  external services and avoid changing real settings or logging in tests.
- Test that the standalone callback supplies settings and configures logging,
  and that an embedded app inherits host context without initializing either.
- Add focused tests for command arguments, API calls, required output,
  stdout/stderr separation, progress suppression, and nonzero errors as applicable.
- For idioms in use, test `-` stdin/stdout handling (via `CliRunner` `input=`
  and captured stdout), refusal to clobber without `--overwrite`, and that a
  dry run leaves state unchanged.
