#!/usr/bin/env bash
#
# Bump the project version in the current working tree.

set -euo pipefail

ROOT_DIR="$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
cd "$ROOT_DIR"

FORCE=false

usage() {
    status="${1:-1}"
    echo "Usage: $0 [options] VERSION"
    echo
    echo "VERSION:"
    echo "  major: bump major version number"
    echo "  minor: bump minor version number"
    echo "  patch: bump patch version number"
    echo
    echo "Options:"
    echo "  -f, --force:  skip confirmation prompt"
    echo "  -h, --help:   show this help message"
    exit "$status"
}

# parse args
while [ "$#" -gt 0 ]; do
    case "$1" in
    -f | --force)
        FORCE=true
        shift
        ;;
    -h | --help)
        usage 0
        ;;
    *)
        break
        ;;
    esac
done

if [ "$#" -ne 1 ]; then
    usage
fi

if [ "$1" != "major" ] && [ "$1" != "minor" ] && [ "$1" != "patch" ]; then
    usage
fi

current_branch="$(git rev-parse --abbrev-ref HEAD)"
if [ "$current_branch" = "HEAD" ]; then
    echo "Error: detached HEAD is not allowed for bump. Check out a release branch."
    exit 1
fi

if [ "$current_branch" = "dev" ] || [ "$current_branch" = "main" ]; then
    echo "Error: do not prepare a version bump directly on protected branch '$current_branch'."
    echo "Create a release branch from dev and run this command there."
    exit 1
fi

if [ -n "$(git status --porcelain)" ]; then
    echo "Error: git is not clean. Commit or stash changes first."
    exit 1
fi

if ! command -v uv > /dev/null 2>&1; then
    echo "Error: uv is not installed. Please install uv from https://docs.astral.sh/uv/"
    exit 1
fi

echo "Would bump version on branch '$current_branch':"
uv version --bump "$1" --dry-run

if [ "$FORCE" = false ]; then
    read -p "Do you want to update pyproject.toml and uv.lock? [y/N] " -n 1 -r
    echo
else
    REPLY="y"
fi
echo

if [[ $REPLY =~ ^[Yy]$ ]]; then
    uv version --bump "$1"
    new_version="$(uv version --short)"

    echo "Bumped to $new_version on branch '$current_branch'."
    echo "Review the changes, update the changelog, and commit through a release PR."
else
    echo "Aborted."
    exit 1
fi
