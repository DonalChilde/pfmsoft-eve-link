# AGENTS.md

## Project Context

Read [PROJECT-OVERVIEW.md](PROJECT-OVERVIEW.md) for the project's purpose,
architecture, key files, dependencies, and project-specific commands. Check
[pyproject.toml](pyproject.toml) for the authoritative Python version,
dependencies, tool configuration, and entry points.

## Writing style

Unless a task requires another style, write generated Markdown and prose using
ISO 24495-1:2023 plain-language principles:

- Use short, direct sentences.
- Use one main idea per paragraph.
- Use active verbs.
- Define terms at first use.
- Use lists for actions and conditions.
- Use "must" for requirements and "should" for recommendations.
- Mark completed, active, and historical information clearly.
- Avoid unnecessary jargon and long headings.

## Commands

- Generate project .venv and install app and dev dependencies: `uv sync`
- Run tests: `uv run pytest`
- Lint: `uv run ruff check`
- Format check .py files: `uv run ruff format --check`
- Format .py files: `uv run ruff format`
- Run an application CLI, if present: `uv run <entry-point>`

Check the project overview or `pyproject.toml` for the actual entry point.
Ask before installing or removing packages, including when a `uv` command
would sync dependencies.

## Environment

Use `uv` and the project-root `.venv`. Follow the Python version constraints
and tool settings in [pyproject.toml](pyproject.toml).

## Project Structure

- `src/` - application or library source code.
- `tests/` - maintained tests; mirror the `src/` structure.
- `docs/` - maintained project documentation.
- `dev/docs/` - development and project setup documentation.
- `dev/prompts/` - development prompts and historical planning context; see
  [its readme](dev/prompts/readme.md) before using a prompt.
- `dev/proof-scripts/` - experimental proof scripts and their supporting files;
  see [its readme](dev/proof-scripts/readme.md). These are not authoritative
  application documentation or maintained regression tests.
- `dev/pytest-logs/` - local pytest logs.
- `dev/scripts/` - development scripts.
- `dev/app-dir/`, `dev/tmp/`, and `dev/secrets/` - ignored local development
  files, temporary files, and secrets, respectively. Do not commit secrets.

See the project overview for project-specific paths and architecture.

## Code Style

- Python code should be documented using Google style docstrings, markdown format.
- Wrap docstrings at approximately 88 characters.
- Docstrings should explain the purpose of a function when it is unclear.
- Docstrings should be kept current after refactors.
- Type hints should always be used in python code.
- Python Functions with multiple args should prefer required key word arguments using `*,`
- Prefer match case over complicated if then statements.
- Prefer modern python language features from the project python version
- Prefer multiple short functions over one long one, except where this makes the code harder to understand.
- Data structures should prefer documented, typed, slotted, kw_only dataclasses over typeddicts over raw loosely typed dicts.

## Testing Rules

- Write tests for all new functions using Red/Green methodology
- Keep tests current through refactors.
- Mock all external dependencies.

## Boundaries

### Allowed without asking

- Read files
- List directory contents
- Run tests in this project
- Lint files in this project
- Format python files in this project

### Ask First

- install or remove packages
- delete files
- push to git or open PRs
