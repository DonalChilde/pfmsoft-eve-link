#!/usr/bin/env bash
#
# Create and push a release tag from the merged release branch.

set -euo pipefail

ROOT_DIR="$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
cd "$ROOT_DIR"

FORCE=false
RELEASABLE_BRANCH="${RELEASABLE_BRANCH:-main}"

usage() {
    status="${1:-1}"
    echo "Usage: $0 [options] [VERSION]"
    echo
    echo "VERSION (optional):"
    echo "  1.2.3 or v1.2.3"
    echo "  If omitted, version is read from 'uv version --short'."
    echo
    echo "Options:"
    echo "  -f, --force:  skip confirmation prompt"
    echo "  -h, --help:   show this help message"
    echo
    echo "Environment variables:"
    echo "  RELEASABLE_BRANCH: required git branch for tagging (default: main)"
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

if [ "$#" -gt 1 ]; then
    usage
fi

current_branch="$(git rev-parse --abbrev-ref HEAD)"
if [ "$current_branch" = "HEAD" ]; then
    echo "Error: detached HEAD is not allowed for tagging. Check out '$RELEASABLE_BRANCH'."
    exit 1
fi

if [ "$current_branch" != "$RELEASABLE_BRANCH" ]; then
    echo "Error: tagging must be run on branch '$RELEASABLE_BRANCH' (current: '$current_branch')."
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

project_version="$(uv version --short)"
version="${1:-$project_version}"
version="${version#v}"
if [ "$version" != "$project_version" ]; then
    echo "Error: requested version '$version' does not match project version '$project_version'."
    exit 1
fi

git fetch origin "$RELEASABLE_BRANCH"
local_commit="$(git rev-parse HEAD)"
remote_commit="$(git rev-parse FETCH_HEAD)"
if [ "$local_commit" != "$remote_commit" ]; then
    echo "Error: local '$RELEASABLE_BRANCH' does not match 'origin/$RELEASABLE_BRANCH'."
    echo "Run 'git pull --ff-only origin $RELEASABLE_BRANCH' and retry."
    exit 1
fi

tag="v$version"

if git rev-parse "$tag" > /dev/null 2>&1; then
    echo "Error: local tag '$tag' already exists."
    exit 1
fi

if git ls-remote --tags origin "refs/tags/$tag" | grep -q .; then
    echo "Error: remote tag '$tag' already exists on origin."
    exit 1
fi

echo "Would create tag '$tag' on '$RELEASABLE_BRANCH' at commit:"
git rev-parse --short "$local_commit"

if [ "$FORCE" = false ]; then
    read -p "Do you want to create and push this tag? [yY] " -n 1 -r
    echo
else
    REPLY="y"
fi
echo

if [[ $REPLY =~ ^[Yy]$ ]]; then
    git tag -a "$tag" -m "$tag"
    if ! git push origin "$tag"; then
        git tag -d "$tag"
        echo "Error: failed to push '$tag'; removed the local tag."
        exit 1
    fi

    echo "Pushed tag '$tag'. Create the GitHub Release for this tag."
else
    echo "Aborted."
    exit 1
fi
