"""Sales tax / VAT by customer region."""
from decimal import Decimal

from billing.money import to_money

RATES = {
    "US-CA": Decimal("0.0725"),
    "US-NY": Decimal("0.04"),
    "US-OR": Decimal("0"),
    "DE": Decimal("0.19"),
    "GB": Decimal("0.20"),
    "IN": Decimal("0.18"),
}


class UnknownRegion(KeyError):
    pass


def rate_for(region: str) -> Decimal:
    try:
        return RATES[region]
    except KeyError:
        raise UnknownRegion(region) from None


def tax_on(amount: Decimal, region: str) -> Decimal:
    return to_money(amount * rate_for(region))
