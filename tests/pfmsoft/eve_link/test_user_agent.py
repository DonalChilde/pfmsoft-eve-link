"""Tests for eve-link User-Agent identity composition."""

import pytest

from pfmsoft.eve_link import __url__, __version__, build_eve_link_user_agent
from pfmsoft.eve_link.snippets.user_agent import HostIdentity


def test_default_user_agent_identifies_eve_link() -> None:
    """Without a host, eve-link is the primary application identity."""
    assert build_eve_link_user_agent() == f"eve-link/{__version__} ({__url__})"


def test_host_identity_precedes_eve_link() -> None:
    """Host identities are preserved in order and comment delimiters are escaped."""
    agent = build_eve_link_user_agent(
        [
            {"product_name": "host", "version": "1", "contact": "contact (team)"},
            {"product_name": "wrapper", "version": "2"},
        ]
    )
    assert agent == (
        rf"host/1 (contact \(team\)) wrapper/2 eve-link/{__version__} ({__url__})"
    )


@pytest.mark.parametrize(
    "host",
    [
        {"product_name": "bad name", "version": "1", "contact": "contact"},
        {"product_name": "host", "version": "1", "contact": "bad\r\nvalue"},
        {"product_name": "host", "version": "1"},
    ],
)
def test_invalid_host_identity_is_rejected(host: HostIdentity) -> None:
    """The composed header rejects invalid hosts rather than forwarding them."""
    with pytest.raises(ValueError):
        build_eve_link_user_agent([host])
