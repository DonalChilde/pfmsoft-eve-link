---
name: update-changelog
description: "Update the Unreleased section of a changelog based on the project's changelog template. Use when recording user-facing changes or reviewing unreleased changelog entries."
---

# Update Changelog

Maintain the host project's `CHANGELOG.md` using its existing format. This skill
updates the Unreleased section only; preparing or publishing releases is outside
its scope. If the user asks only for a review, report findings without editing.

## Establish the changes

1. Read the changelog, project instructions, and relevant project documentation.
   Identify the actual Unreleased entry, not the commented-out release template.
2. Use the user's specified changes or comparison range when provided. Otherwise,
   use the current task's changes when their scope is clear. For a broader update,
   identify the last release baseline from the changelog and verify it exists in
   Git before examining subsequent commits and relevant diffs. Include uncommitted
   changes only when they are in scope.
3. If the scope, baseline, or behavior cannot be established reliably, ask for
   clarification rather than guessing. Inspect the relevant code, tests, and
   documentation to verify what actually changed; commit messages and plans alone
   are not proof of behavior.

## Update Unreleased

- Record meaningful user-facing changes only, such as changes to supported
  features, public APIs, CLI behavior, compatibility, or installation. Exclude
  internal refactoring and development-only maintenance unless users are
  directly affected.
- Place concise, specific entries under the existing `Added`, `Changed`,
  `Deprecated`, `Removed`, `Fixed`, or `Security` heading as appropriate.
  Describe the user impact, not implementation details. Do not invent claims,
  issue numbers, links, or security implications.
- Check existing entries first. Avoid duplicates and preserve unrelated entries;
  update an existing entry when the newly verified behavior refines it.
- If an overview is present, replace its placeholder or revise it only when
  supported changes warrant a summary. Keep it consistent with all existing
  Unreleased entries, not just the changes currently being reviewed.
- Preserve the existing heading text, category order, empty categories, compare
  links, markers, comments, and commented release template. Do not alter release
  history, versions, dates, tags, or placeholder repository values.
- If no qualifying changes are found, leave the file unchanged and say so.

## Verify

Review the diff to confirm all new claims are supported, each change is in the
right category, and only the intended Unreleased content changed. Report the
scope reviewed, any uncertainty, and whether the changelog was updated. Do not
commit, tag, or publish as part of this skill.
