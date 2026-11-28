from decimal import Decimal

from billing.money import format_money, to_money


def test_to_money_rounds_half_up():
    assert to_money("2.345") == Decimal("2.35")
    assert to_money("2.344") == Decimal("2.34")


def test_to_money_accepts_floats_without_binary_noise():
    assert to_money(0.1 + 0.2) == Decimal("0.30")


def test_format_money_with_explicit_currency():
    assert format_money(Decimal("1234.5"), "GBP") == "£1,234.50"


def test_format_negative_amount():
    assert format_money(Decimal("-5"), "EUR") == "-€5.00"
