"""Generated response models for Insurance."""

import msgspec


class GetInsurancePricesResponseItemLevelsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetInsurancePrices.

    level object
    """

    cost: float
    name: str
    payout: float


class GetInsurancePricesResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetInsurancePrices."""

    levels: list[GetInsurancePricesResponseItemLevelsItem]
    type_id: int


type GetInsurancePricesResponse = list[GetInsurancePricesResponseItem]

__all__ = [
    "GetInsurancePricesResponse",
    "GetInsurancePricesResponseItem",
    "GetInsurancePricesResponseItemLevelsItem",
]
