"""Coupon codes."""
from dataclasses import dataclass
from decimal import Decimal

from billing.money import to_money


@dataclass(frozen=True)
class Coupon:
    code: str
    percent: Decimal = Decimal("0")
    fixed: Decimal = Decimal("0")
    min_spend: Decimal = Decimal("0")


COUPONS = {
    "WELCOME10": Coupon("WELCOME10", percent=Decimal("0.10")),
    "SAVE15": Coupon("SAVE15", fixed=Decimal("15"), min_spend=Decimal("65")),
    "VIP25": Coupon("VIP25", percent=Decimal("0.25"), min_spend=Decimal("200")),
}


class InvalidCoupon(ValueError):
    pass


def discount_for(code: str | None, subtotal: Decimal) -> Decimal:
    """Discount for a coupon; 0 when the order is under the coupon's minimum spend."""
    if not code:
        return Decimal("0.00")
    coupon = COUPONS.get(code.upper())
    if coupon is None:
        raise InvalidCoupon(code)
    if subtotal < coupon.min_spend:
        return Decimal("0.00")
    return to_money(min(subtotal, subtotal * coupon.percent + coupon.fixed))
