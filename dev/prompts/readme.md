# Prompts

This directory holds planning and implementation prompts for past, current, and
future development work. It is a working record, not a maintained feature
reference.

## Status and authority

- The prompt selected for the current task is the active specification.
- An active prompt may record completed decisions, implementation status,
  validation results, and remaining questions.
- A prompt can be updated during development to refine the plan or reflect the
  current state.
- Completed and historical prompts remain in place as context. They may contain
  superseded plans, obsolete assumptions, or implementation details that no
  longer match the application.
- Only the active prompt and its approved decisions control the current task.
  Do not silently apply decisions from unrelated prompts.

The current source of truth is the implemented application code, maintained
tests, and maintained documentation. A prompt never overrides them by
accident or by mere presence in this directory.

## Using a prompt

Before implementing a prompt:

1. Read the repository instructions and the relevant parts of the current code.
2. Identify its purpose, controlling decisions, implementation status, and
   unresolved questions.
3. Treat proposed designs and assumptions separately from approved decisions.
   Implement only approved work unless the current task explicitly asks for
   planning or for a decision to be made.
4. Verify that other prompts, proof scripts, or old implementations do not
   conflict with the current prompt. Those records are context, not authority.

During implementation:

- Keep required behavior and architectural decisions in the prompt current.
- Record completed work and validation in the prompt when that information is
  useful to later contributors.
- Mark superseded requirements clearly rather than deleting the historical
  rationale.
- Move durable user-facing behavior and API documentation to the maintained
  documentation and code surfaces. Do not rely on this directory for it.

## Proof scripts and templates

Proof scripts are temporary experiments that may be one or more generations
behind the application. They do not need to remain compatible with the current
implementation. Use maintained code, tests, and documentation for verification.

Prompt files may use repository-relative links so they remain navigable. Verify
linked code and data when assessing a prompt; do not assume a link describes
current behavior.

This readme should only be updated to revise the general instructions for this
directory.
