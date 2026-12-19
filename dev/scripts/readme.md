# Dev Scripts

## Version and release

Run these scripts from any directory inside the repository:

```console
./dev/scripts/bump.sh patch
./dev/scripts/tag.sh
```

`bump.sh` accepts `major`, `minor`, or `patch`. It updates the project version
on the current release branch and leaves the changes uncommitted for review in
a release PR. It does not commit or push, and it rejects protected `dev` and
`main` branches.

`tag.sh` runs only from current `main`. It verifies that local `main` exactly
matches `origin/main`, that the tag matches the project version, and that the
tag does not already exist. It creates and pushes only the annotated tag.

Use `-h` or `--help` with either script for command details.

## Dependency report

```console
./dev/scripts/dependency-report.py
```

Use the report as input to a normal feature branch and PR. Do not update
dependencies directly on `dev` or `main`.
