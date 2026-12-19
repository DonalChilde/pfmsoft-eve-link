# /// script
# requires-python = ">=3.15"
# dependencies = [
#   "pytest>=9.2.0",
#   "pytest-cov>=7.1.0",
#   "ruff>=0.17.6",
# ]
# [tool.uv]
# exclude-newer = "1 week"
# ///
"""Tests for User-Agent identity composition."""

import sys

import pytest

from pfmsoft.eve_link.snippets.user_agent import HostIdentity, build_user_agent


def test_build_user_agent_with_a_single_identity() -> None:
    """Build a header without implicitly appending an application."""
    app: HostIdentity = {
        "product_name": "MyApp",
        "version": "1.0",
        "contact": "https://example.com",
    }

    assert build_user_agent([app]) == "MyApp/1.0 (https://example.com)"


def test_build_user_agent_with_a_chain() -> None:
    """Keep the supplied order and allow optional dependency fields."""
    app: HostIdentity = {
        "product_name": "MyApp",
        "version": "1.0",
        "contact": "https://example.com",
    }
    library: HostIdentity = {"product_name": "MyLibrary", "version": "2.0"}
    dependency: HostIdentity = {"product_name": "Dependency"}

    assert build_user_agent([app, library, dependency]) == (
        "MyApp/1.0 (https://example.com) MyLibrary/2.0 Dependency"
    )


def test_contact_escaping() -> None:
    """Escape comment delimiters and backslashes in contact information."""
    app: HostIdentity = {
        "product_name": "App",
        "version": "1",
        "contact": r"contact (team)\help",
    }

    assert build_user_agent([app]) == r"App/1 (contact \(team\)\\help)"


def test_empty_chain_is_rejected() -> None:
    """Require an explicitly supplied primary identity."""
    with pytest.raises(ValueError, match="primary application"):
        build_user_agent([])


@pytest.mark.parametrize(
    ("app", "missing"),
    [
        ({"product_name": "App", "contact": "example.com"}, "version"),
        ({"product_name": "App", "version": "1"}, "contact"),
    ],
)
def test_primary_identity_requires_version_and_contact(
    app: HostIdentity, missing: str
) -> None:
    """Require version and contact on the first identity."""
    with pytest.raises(
        ValueError, match=f"primary host identity must include {missing}"
    ):
        build_user_agent([app])


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("product_name", "My App"),
        ("product_name", "App/Other"),
        ("version", "1/2"),
        ("version", ""),
        ("contact", "mail@example.com\r\nInjected: value"),
        ("contact", "caf\u00e9"),
    ],
)
def test_invalid_fields_are_rejected(field: str, value: str) -> None:
    """Reject malformed tokens and unsafe contact values."""
    app: HostIdentity = {
        "product_name": value if field == "product_name" else "App",
        "version": value if field == "version" else "1",
        "contact": value if field == "contact" else "example.com",
    }

    with pytest.raises(ValueError, match=f"host identity 0 {field}"):
        build_user_agent([app])


def test_dependency_contact_and_token_punctuation() -> None:
    """Allow HTTP token punctuation and contact without a dependency version."""
    app: HostIdentity = {
        "product_name": "App",
        "version": "1",
        "contact": "example.com",
    }
    library: HostIdentity = {
        "product_name": "Lib!#$%&'*+-.^_`|~",
        "contact": "library@example.com",
    }

    assert build_user_agent([app, library]) == (
        "App/1 (example.com) Lib!#$%&'*+-.^_`|~ (library@example.com)"
    )


if __name__ == "__main__":
    # Pass any extra CLI args (e.g., -v, -k) straight to pytest
    sys.exit(pytest.main([__file__, *sys.argv[1:]]))
