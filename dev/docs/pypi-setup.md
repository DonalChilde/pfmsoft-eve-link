# Publish to PyPI

The
[`pypi-publish.yaml`](../../.github/workflows/pypi-publish.yaml) workflow builds
the source and wheel distributions and handles two publication paths:

- A push to `main` publishes the built version to TestPyPI.
- A published GitHub Release targeting `main` publishes the tagged version to
  PyPI.

## One-time repository setup

Create two GitHub environments for this repository:

- `testpypi`
- `pypi`

Add any required reviewers or deployment protection rules to the environments.
The release job is intentionally separate from the main-push job so protection
rules can differ.

## One-time package-index setup

Configure a trusted publisher for the package on both TestPyPI and PyPI. Use
these values for each publisher:

- Repository owner: `DonalChilde`
- Repository name: _REPOSITORY_NAME_
- Workflow: `pypi-publish.yaml`
- Environment: `testpypi` on TestPyPI or `pypi` on PyPI

No PyPI API token is needed. The publish jobs use GitHub's OIDC token.

## Release behavior

The version in `pyproject.toml` must be new on the destination index. Python
package indexes do not allow an uploaded distribution to be replaced. Confirm
that the version has not already been published before pushing `main` or
publishing a GitHub Release.

For the release path, create and publish the GitHub Release from the version tag
that points at the reviewed `main` commit. The release target must be `main`.

See PyPA's
[publishing guide](https://packaging.python.org/en/latest/guides/publishing-package-distribution-releases-using-github-actions-ci-cd-workflows/#publishing-package-distribution-releases-using-github-actions-ci-cd-workflows)
for the current package-index setup instructions.
