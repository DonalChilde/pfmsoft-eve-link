---
name: pfmsoft-zensical-docs
description: "Create, revise, or review Zensical documentation for pfmsoft apps, including reader journeys, consistent style, source verification, and safe validation."
---

# pfmsoft Zensical documentation

Produce accurate, task-oriented documentation that fits the host project.
These conventions are based on Eve Auth Manager and are candidates for a
shared pfmsoft style, not yet validated across the family. Adapt them to the
project's audience and existing conventions; do not copy its app-specific
commands, page structure, configuration, or branding.

## Discover before writing

1. Read the host project's instructions, dependency and tool configuration,
   README, existing documentation, and Zensical configuration. Identify the
   installed Zensical version, site structure, navigation, enabled features,
   build commands, and publication status.
2. Identify the intended readers and their main tasks. Inventory the public
   CLI and API, configuration, operational and security concerns, and
   existing documentation gaps relevant to the request.
3. Verify claims against current implementation, public exports, rendered CLI
   help, and maintained tests. Treat historical plans, generated examples,
   and existing prose as leads, not proof of current behavior.
4. Review relevant official Zensical documentation, starting with
   [Get started](https://zensical.org/docs/get-started/). Check feature syntax
   and build options against the installed version: online documentation may
   describe a newer release. Use the site as a style example, not as prose to
   copy.

Discover project-specific decisions rather than assuming a site is already
configured or published. Follow the host's approval rules for dependencies,
file deletion, publishing, and other changes.

## Design and writing

- Start with a brief purpose and audience, then lead with the task or answer.
  Use descriptive headings, short paragraphs, consistent terminology, and a
  predictable hierarchy.
- Separate tutorials, focused guides, reference, operations, and
  troubleshooting when the project needs them. Link related material and give
  substantial topics a canonical home; keep the README useful on its own.
- State prerequisites and platform or shell assumptions before steps. Provide
  small, complete examples with clearly labeled placeholders and expected
  results where useful. Distinguish executable examples from signature
  notation or illustrative output.
- Describe observable defaults, input precedence, output, errors, lifecycle,
  side effects, and meaningful partial-failure or recovery cases where relevant.
  Put security and destructive-operation warnings next to the affected
  workflow, with links to fuller operational guidance.
- Use original project-specific prose and examples. Prefer plain Markdown;
  use tabs, admonitions, code-copy features, and other Zensical features when
  they improve comprehension and are supported by the project.
- Keep navigation and links consistent with the pages actually intended for
  publication. Preserve useful existing guidance and avoid publishing starter
  content as project help. Do not treat a configured URL as proof of a live
  deployment.

## Reconcile documentation surfaces

- Check examples, CLI help, site documentation, and public docstrings for
  consistency with the implemented behavior. Pay particular attention to
  option visibility, input and output shapes, exceptions, side effects,
  cancellation, partial success, and safe recovery.
- Fix directly related CLI help or docstrings only when the task and host
  instructions permit code changes. Otherwise report discrepancies with
  evidence instead of silently changing application behavior.
- Do not document private implementation as public API or promise behavior
  the code does not guarantee. Clearly distinguish current behavior from
  proposed or unverified behavior.

## Validate safely

1. Check the installed tool's supported commands and run the project's
   documentation checks. Use a clean strict build when supported; otherwise
   use the available build and report the limitation. Do not sync or install
   dependencies without the required approval.
2. Check navigation, internal links and anchors, relevant external links, and
   search inclusion or exclusion. Inspect representative rendered pages,
   warnings, code blocks, and a narrow viewport when preview is available.
   Record anything that could not be checked.
3. Check executable examples against actual imports, signatures, and CLI
   behavior. Parse code blocks where useful, and run representative examples
   only with isolated data and mocked external boundaries. Never expose real
   secrets or run real authorization, revocation, reset, or other destructive
   operations as documentation checks.
4. Review the diff for stale or contradictory guidance, unsupported claims,
   accidental secrets, unrelated configuration changes, and accessibility
   issues such as unclear links or meaning conveyed only by color.
5. Run relevant focused tests and lint checks when code or executable examples
   change. Documentation-only changes need only the documentation checks
   applicable to the project.

## Report

Summarize what changed or, for a review, the actionable findings and their
evidence. Report validation performed, unresolved discrepancies, and external
workflows or rendering checks that could not be exercised. Do not claim a site
is deployed or an example is verified without evidence.
