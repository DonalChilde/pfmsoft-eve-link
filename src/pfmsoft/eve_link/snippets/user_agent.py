# /// script
# requires-python = ">=3.15"
# [tool.uv]
# exclude-newer = "1 week"
# ///
"""User-Agent identity composition for outbound HTTP requests.

Version: 1.0.0
Source Url: https://gist.github.com/592c0b44f307dc27026c4a9e2e61fa75
Release Date: 2026-12-16

"""

from collections.abc import Mapping, Sequence
from string import ascii_letters, digits
from typing import NotRequired, ReadOnly, TypedDict, TypeGuard


class HostIdentity(TypedDict):
    """One application or dependency in a host-provided User-Agent chain."""

    product_name: ReadOnly[str]
    version: NotRequired[ReadOnly[str]]
    contact: NotRequired[ReadOnly[str]]


_HTTP_TOKEN_CHARACTERS = frozenset(ascii_letters + digits + "!#$%&'*+-.^_`|~")


def _validate_visible_ascii(value: object, *, field_name: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field_name} must be a non-empty string.")
    if any(ord(character) < 0x20 or ord(character) > 0x7E for character in value):
        raise ValueError(f"{field_name} must contain only printable ASCII characters.")
    return value


def _validate_http_token(value: object, *, field_name: str) -> str:
    token = _validate_visible_ascii(value, field_name=field_name)
    if any(character not in _HTTP_TOKEN_CHARACTERS for character in token):
        raise ValueError(f"{field_name} must contain only HTTP token characters.")
    return token


def _is_mapping(value: object) -> TypeGuard[Mapping[object, object]]:
    return isinstance(value, Mapping)


def _format_agent(agent: object, *, index: int) -> str:
    if not _is_mapping(agent):
        raise ValueError(f"Host identity at position {index} must be a mapping.")

    host_product = _validate_http_token(
        agent.get("product_name"), field_name=f"host identity {index} product_name"
    )
    for field in ("version", "contact"):
        if index == 0 and field not in agent:
            raise ValueError(f"The primary host identity must include {field}.")
    if "version" in agent:
        version = _validate_http_token(
            agent["version"], field_name=f"host identity {index} version"
        )
        host_product += f"/{version}"
    if "contact" in agent:
        contact = _validate_visible_ascii(
            agent["contact"], field_name=f"host identity {index} contact"
        )
        escaped_contact = (
            contact.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        )
        host_product += f" ({escaped_contact})"
    return host_product


def build_user_agent(
    identities: Sequence[HostIdentity],
) -> str:
    """Build a User-Agent from an application-to-dependency identity chain.

    Args:
        identities: Nonempty sequence ordered from the primary application to
            the library making the request. The primary identity must include
            a version and contact; later identities may omit either.

    Returns:
        The formatted User-Agent header value.

    Raises:
        ValueError: If the chain or an identity is invalid.
    """
    if not identities:
        raise ValueError("The host identity chain must include a primary application.")

    rendered_agents = [
        _format_agent(agent, index=index) for index, agent in enumerate(identities)
    ]
    return " ".join(rendered_agents)


if __name__ == "__main__":
    app: HostIdentity = {
        "product_name": "MyApp",
        "version": "1.0",
        "contact": "https://example.com",
    }
    library: HostIdentity = {"product_name": "MyLibrary", "version": "2.0"}
    print(build_user_agent([app, library]))

    library_with_contact: HostIdentity = {
        "product_name": "MyLibrary",
        "version": "2.0",
        "contact": "https://example.com/library",
    }
    dependency: HostIdentity = {
        "product_name": "MyDependency",
        "version": "3.0",
        "contact": "https://example.com/dependency",
    }
    print(build_user_agent([app, library_with_contact, dependency]))
