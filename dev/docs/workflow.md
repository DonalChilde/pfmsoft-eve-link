# Development Workflow

This repository uses PR-only updates for both `dev` and `main`:

- `dev` is the integration branch for ongoing work.
- `main` is the releasable branch.
- Feature and release-preparation branches are squash-merged into `dev`.
- `dev` is merged into `main` with a regular merge commit.
- After a release, `main` is merged back into `dev` with a regular merge commit.

Do not push either protected branch directly.

## Branch model

| Situation           | Branch from | PR into            | Merge method         |
| ------------------- | ----------- | ------------------ | -------------------- |
| Feature or bug fix  | `dev`       | `dev`              | Squash               |
| Release preparation | `dev`       | `dev`              | Squash               |
| Release promotion   | `dev`       | `main`             | Regular merge commit |
| Release back-merge  | `main`      | `dev`              | Regular merge commit |
| Hotfix              | `main`      | `main`, then `dev` | Review per PR        |

GitHub typically configures merge methods at the repository level rather than
per branch. Enable squash merges and regular merge commits, then follow the
merge-method convention above.

## Feature work

1. Open an issue when the work benefits from a durable description and
   acceptance criteria.
2. Update `dev` and create a branch:

   ```console
   git switch dev
   git pull --ff-only
   git switch -c 58-short-description
   ```

3. Implement the change, including tests and documentation where needed.
4. Make focused commits with descriptive messages.
5. Run the local checks:

   ```console
   uv run pytest
   uv run ruff check
   uv run ruff format --check
   ```

6. Push the branch:

   ```console
   git push -u origin 58-short-description
   ```

7. Open a PR with `dev` as the base. Use `Closes #58` in the PR body when the
   work closes an issue.
8. Review the completed diff and wait for required CI. Merge with squash and
   delete the source branch.

## Releases

Version changes are prepared on a branch and merged into `dev` before `dev` is
promoted to `main`. This keeps the version and changelog on both protected
branches and makes the `dev`-to-`main` PR a true release promotion.

### 1. Prepare the release branch

```console
git switch dev
git pull --ff-only
git switch -c release/vX.Y.Z
./dev/scripts/bump.sh patch
```

Replace `patch` with `minor` or `major` when appropriate. The bump script
updates `pyproject.toml` and `uv.lock` in the working tree; it does not commit
or push.

Promote the changelog's `Unreleased` entry to the new version, set its compare
links and release date, and add a fresh `Unreleased` section.

### 2. Verify the release branch

```console
uv run pytest
uv run ruff check
uv run ruff format --check
uv build
```

Commit the version, lockfile, changelog, and release-related documentation.
Push the branch and open a PR into `dev`.

### 3. Merge into `dev`

Confirm that the PR base is `dev` and all required checks pass. Squash-merge
the release PR and delete the release branch.

### 4. Promote to `main`

Open a PR from `dev` into `main`. Review the complete release diff and use a
regular merge commit after required CI passes. A merge commit preserves the
individual feature commits represented by the release.

### 5. Tag the merged commit

```console
git switch main
git pull --ff-only
./dev/scripts/tag.sh
```

The tag script:

- requires a clean working tree on `main`;
- fetches `origin/main` and requires exact equality with the local branch;
- requires the requested tag to match the version in `pyproject.toml`;
- rejects existing local or remote tags; and
- pushes the tag only, never `main`.

Use `./dev/scripts/tag.sh vX.Y.Z` only when supplying the same version
explicitly is useful. Otherwise, the project version is used automatically.

### 6. Publish

Create a GitHub Release for the new tag and review its generated notes.
Publishing the GitHub Release triggers the PyPI workflow, so do not publish
until the tag and commit have been reviewed.

Do not reuse or force-move a published version tag. If a tag or release is
wrong, assess whether an artifact was already published before deleting
anything and choose the next valid version.

### 7. Merge `main` back into `dev`

The promotion in step 4 creates a merge commit on `main` that `dev` does not
have. You must merge it back so the next release PR is up to date with `main`.

```console
gh pr create --base dev --head main --title "Merge main back into dev"
gh pr merge --merge
```

Wait for required CI before merging. Use a regular merge commit. A squash merge
does not record `main` as merged. Do not delete `main`.

## Hotfixes

1. Create `hotfix/short-description` from current `main`.
2. Implement and verify the fix, including any version and changelog update.
3. Open a PR into `main` and merge it through the protected-branch rules.
4. Open a separate PR containing the same fix into `dev`. Do not rely on the
   next release to remember this step.
5. If the hotfix changes the published version, tag the merged `main` commit
   and publish a GitHub Release using the normal tagging steps.

## Dependency updates

Run `./dev/scripts/dependency-report.py` to inspect available updates, then make
dependency changes through the normal feature-branch and PR process. Do not
update dependencies directly on `dev` or `main`.

## Branch protection

Configure equivalent GitHub rulesets for `dev` and `main`:

1. Require a pull request before merging.
2. Require the `CI / checks` status check before merging.
3. Require the branch to be up to date before merging.
4. Require conversation resolution.
5. Block force pushes and branch deletion.
6. Leave required approvals at zero for a solo maintainer. A PR author's own
   approval cannot supply the independent review that an approval requirement
   is intended to enforce.
7. Decide explicitly whether administrators may bypass the rule for emergency
   recovery. Disallowing bypass is stricter.

Create the rules after the CI workflow has run at least once so GitHub can
offer the `CI / checks` status as a required check.

## Useful commands

```console
# Keep a branch current without creating a merge commit.
git pull --ff-only

# Inspect a PR's base branch, head branch, and checks.
gh pr view --json baseRefName,headRefName,statusCheckRollup

# Merge using the intended method.
gh pr merge --squash
gh pr merge --merge
```

Prefer the GitHub PR checks and diff view for the final review. Local test
success does not replace the branch's required CI status.
