---
name: python-documentation
description: "Write, revise, or review Python docstrings, module documentation, and API references. Use when Python documentation is the primary task or a code change requires substantial documentation work."
---

# Python documentation

Follow the Python documentation conventions in `AGENTS.md` and the tool
configuration in `pyproject.toml`. Those files are authoritative; this skill
provides additional guidance and examples rather than replacing their rules.

## What to document

- Document public modules, classes, functions, and methods for their callers.
  Explain purpose and observable behavior, especially constraints, side effects,
  ownership, important defaults, and error conditions.
- Document non-obvious internal behavior when the explanation helps maintainers.
  Prefer explaining why a decision exists rather than repeating the code.
- Use `Args`, `Returns` or `Yields`, and `Raises` sections where they add useful
  contract details. Include `Examples` when usage would otherwise be unclear.
  Do not invent sections or repeat information that is obvious from the signature.
- Prefer precise, concise language. Distinguish guaranteed behavior from
  implementation details and avoid promises the code does not make.
- Use Markdown, not reStructuredText, for documentation markup, including
  inside Google-style docstrings. Use single backticks for inline code; use a
  longer backtick delimiter when the code itself contains a backtick.
- Update affected docstrings and related documentation when behavior changes.
  Do not document planned or imagined behavior as if it already exists.

## Verify before writing

1. Read the implementation, type annotations, relevant callers, and tests as
   needed to establish the actual contract.
2. Check argument meanings, return values, exceptions, side effects, and default
   behavior against the code. Document exceptions at the relevant API boundary,
   including meaningful exceptions propagated to callers.
3. Keep examples consistent with real imports and signatures. Prefer small,
   self-contained examples; verify executable examples when practical and avoid
   real credentials, personal data, or network dependencies.
4. Review the rendered result or run the project's documentation checks when
   they exist and are relevant. For code changes, also run the applicable
   focused tests and lint checks.

## Examples

Summarize a module's responsibility, rather than listing everything it contains:

```python
"""Helpers for normalizing case-insensitive user identifiers."""
```

For a class, describe the purpose and any attributes that need explanation:

```python
from dataclasses import dataclass


@dataclass(slots=True, kw_only=True)
class RetryPolicy:
    """Describe retry limits for an operation.

    Attributes:
        max_attempts: Maximum number of attempts, including the first.
        delay_seconds: Delay between attempts, in seconds.
    """

    max_attempts: int
    delay_seconds: float
```

A short docstring is enough when the signature and name make the contract clear:

```python
def is_ready(*, pending: int) -> bool:
    """Return whether no tasks remain pending."""
    return pending == 0
```

For a richer contract, explain behavior that the signature cannot convey:

```python
def first_line(text: str, *, max_length: int) -> str:
    """Return the first line, truncated to a maximum length.

    Args:
        text: Input text; an empty string produces an empty result.
        max_length: Maximum number of characters in the result.

    Returns:
        The first line without its line terminator.

    Raises:
        ValueError: If max_length is negative.
    """
    if max_length < 0:
        raise ValueError("max_length must be non-negative")
    return next(iter(text.splitlines()), "")[:max_length]
```

For a generator, describe what each yielded value represents rather than
describing the generator object itself:

```python
from collections.abc import Iterator


def nonempty_lines(text: str) -> Iterator[str]:
    """Yield nonempty lines in their original order, without line terminators."""
    yield from (line for line in text.splitlines() if line)
```
