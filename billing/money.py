"""Money helpers. All amounts are Decimal, rounded half-up to cents."""
from decimal import ROUND_HALF_UP, Decimal

from billing import config

CENT = Decimal("0.01")
SYMBOLS = {"USD": "$", "EUR": "€", "GBP": "£"}


def to_money(value) -> Decimal:
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)


def format_money(amount: Decimal, currency: str | None = None) -> str:
    currency = currency or config.settings.currency
    sign = "-" if amount < 0 else ""
    return f"{sign}{SYMBOLS[currency]}{abs(to_money(amount)):,.2f}"
