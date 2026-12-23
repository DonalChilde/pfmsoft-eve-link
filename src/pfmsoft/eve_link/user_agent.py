"""Compose the eve-link identity with an embedding application's identity."""

from collections.abc import Sequence

from pfmsoft.eve_link import __url__, __version__
from pfmsoft.eve_link.snippets.user_agent import HostIdentity, build_user_agent


def build_eve_link_user_agent(
    host_identities: Sequence[HostIdentity] = (),
) -> str:
    """Build a validated host-to-eve-link User-Agent chain.

    The first host identity must include a version and contact. If no host is
    supplied, eve-link is the primary identity. Invalid identity fields raise
    ValueError.
    """
    eve_link: HostIdentity = {
        "product_name": "eve-link",
        "version": __version__,
        "contact": __url__,
    }
    return build_user_agent([*host_identities, eve_link])
