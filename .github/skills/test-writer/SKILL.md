---
name: test-writer
description: "Write or improve pytest tests in a Python project. Use when asked to add, create, generate, repair, or review tests; add coverage; implement a TDD red/green cycle; or test a function, class, or module. Discover and follow the host project's layout, fixtures, markers, tooling, and conventions."
argument-hint: "describe the function, class, or module to test"
---

# Test Writer

## Scope

Write focused pytest tests that verify observable behavior rather than
implementation details. Follow the conventions and supported Python version of
the current repository; do not assume this skill's authoring repository is the
host project.

## Discover Project Conventions First

Before editing tests, inspect the minimum relevant project context:

- repository instructions such as `AGENTS.md`;
- `pyproject.toml`, `pytest.ini`, `tox.ini`, or equivalent configuration;
- existing nearby tests and the package layout;
- `conftest.py` files for reusable fixtures;
- the project manifest or task runner for authoritative test, lint, and format
  commands.

Determine from evidence rather than defaults:

- Python version and supported pytest version;
- test root, file naming, import style, and source/test mirroring;
- fixture, marker, parametrization, mocking, and async-test conventions;
- formatting, linting, typing, and docstring requirements;
- whether expensive network, filesystem, database, or integration tests are
  gated;
- where test resources belong and how the project loads packaged data.

Ask for clarification only when the requirement is ambiguous after repository
inspection.

## Test Design

Choose the smallest set of cases that establishes the requested contract:

- primary success behavior;
- meaningful boundary and edge cases;
- invalid input and error behavior;
- state, ordering, or side effects when externally observable;
- integration cases only when a unit test cannot establish the contract.

Prefer:

- existing fixtures and helpers over duplicate setup;
- `tmp_path`, `monkeypatch`, and dependency injection over global state;
- focused mocks of external boundaries over mocking the code under test;
- clear assertions over snapshots of large incidental structures;
- parametrization for genuinely equivalent cases;
- tests that fail for the missing or incorrect behavior, not merely because an
  implementation detail changed.

Do not add tests for language/framework behavior, trivial accessors, constants,
or implementation structure unless the task explicitly requires them.

## Fixtures, Resources, and External Dependencies

- Reuse the nearest applicable fixture and `conftest.py` helpers.
- Add a fixture at the narrowest shared scope that avoids duplication.
- Keep test data small and representative; use existing project resources when
  available.
- Mock or isolate external systems according to repository policy.
- Mark slow, network, integration, or platform-specific tests using the
  project's established markers and configuration.
- Load packaged test resources using the project's existing mechanism rather
  than hard-coded repository-relative assumptions.

## Standard Shape

Use the host project's actual naming and typing conventions. When no
conflicting convention exists, a focused test may follow this shape:

```python
"""Tests for <module path>."""

import pytest

from <package>.<module_path> import <symbol_under_test>


def test_<behavior>() -> None:
    """Describe the externally meaningful behavior."""
    result = <symbol_under_test>(...)

    assert result == ...


def test_<invalid_case>() -> None:
    """Report invalid input with the established exception."""
    with pytest.raises(ValueError, match="expected diagnostic"):
        <symbol_under_test>(invalid_argument)
```

## Procedure

1. **Identify the contract**: target symbol, public behavior, inputs, outputs,
   side effects, and required error semantics.
2. **Read the implementation and nearby tests**: understand actual boundaries
   and avoid duplicating existing coverage.
3. **Choose the correct test location** from the host project's established
   source/test layout.
4. **List the focused cases** needed to establish the contract.
5. **Write failing tests first** when changing behavior or following TDD.
6. **Run the narrowest relevant test command** from the project configuration.
   Confirm new tests fail for the intended reason.
7. **Implement the required production change** only when the request includes
   implementation; otherwise report the test result.
8. **Run targeted tests again** and verify the expected green result.
9. **Run formatting, linting, and any relevant type checks** on changed files
   using project commands.
10. **Escalate to the broader suite** only when targeted validation passes or
    the request requires it.

## Running Tests

Do not assume `pytest`, `uv run pytest`, `poetry run pytest`, or a virtual
environment location. Use the command declared by the host project, typically
found in:

- its dependency manifest or task runner;
- contributor/project instructions;
- CI configuration;
- an existing test command in nearby documentation.

Prefer a focused selector for the affected test file or test name before
running the full suite. Use coverage commands only when coverage is part of the
requirement or useful to investigate a missing behavior path.

Do not install, remove, or sync dependencies without authorization required by
the host project's instructions. Report baseline failures separately from
failures caused by the new tests or implementation.
