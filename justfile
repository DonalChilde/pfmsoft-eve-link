# The command run by default
default:
    @just --list

# Clean Python cache files
clean-py: 
    @echo "Cleaning Python cache files..."
    find . -name '__pycache__' -exec rm -fr {} +

# Clean local git branches - removes local branches that are not tracked on origin.
git-cleanup force="":
    @echo "Checking for stale local branches..."
    @echo "Pass --force to delete unmerged branches."
    @delete_command="git branch -d"; \
    if [ "{{force}}" = "--force" ]; then delete_command="git branch -D"; fi; \
    branches=$(git fetch --prune >/dev/null 2>&1 && git branch -vv | awk '/: gone]/ {print $1}'); \
    if [ -n "$branches" ]; then \
        echo "Branches eligible for deletion:"; \
        printf '%s\n' "$branches"; \
        printf "Delete these branches? [y/N] "; \
        read answer; \
        case "$answer" in \
            [Yy]|[Yy][Ee][Ss]) $delete_command $branches ;; \
            *) echo "Aborted."; exit 1 ;; \
        esac; \
    else \
        echo "No stale local branches found."; \
    fi

# Run tests with pytest
test:
    @echo "Running tests..."
    uv run pytest

# Run tests with coverage
coverage:
    @echo "Running tests with coverage..."
    uv run pytest --cov=src --cov-report=term-missing

# Run lint and formatting checks
ruff:
    @echo "Running lint checks..."
    uv run ruff check
    @echo "Checking formatting..."
    uv run ruff format --check

# Build source and wheel distributions
build:
    @echo "Building distributions..."
    uv build

# Run type checks with typer
ty-check:
    @echo "Running type checks..."
    uv run ty check src/ tests/

# Build documentation
docs:
    @echo "Building documentation..."
    uv run --no-sync zensical build --clean --strict

# Reproduce the GitHub CI checks
ci:
    @echo "Installing locked dependencies..."
    uv sync --locked
    just ruff
    just ty-check
    just docs
    _TYPER_FORCE_DISABLE_TERMINAL=1 just test
    just build
    
