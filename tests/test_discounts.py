from decimal import Decimal

import pytest

from billing import fake
from billing.discounts import InvalidCoupon, discount_for
from billing.invoice import build_invoice


def test_no_coupon_means_no_discount():
    assert discount_for(None, Decimal("50")) == Decimal("0.00")


def test_percentage_coupon():
    assert discount_for("WELCOME10", Decimal("80.00")) == Decimal("8.00")


def test_coupon_codes_are_case_insensitive():
    assert discount_for("welcome10", Decimal("80.00")) == Decimal("8.00")


def test_fixed_coupon_below_minimum_spend_gives_nothing():
    assert discount_for("SAVE15", Decimal("64.99")) == Decimal("0.00")


def test_fixed_coupon_above_minimum_spend():
    assert discount_for("SAVE15", Decimal("65.00")) == Decimal("15.00")


def test_invalid_coupon_raises():
    with pytest.raises(InvalidCoupon):
        discount_for("FREESTUFF", Decimal("10"))


# FLAKY (demo): unseeded random test data. fake.order() draws prices and quantities from an
# unseeded RNG; about 1 order in 4 is under SAVE15's $65 minimum spend, so no discount applies.
# Fix: build the order explicitly (or seed the generator) so it is always above the minimum.
def test_save15_coupon_on_typical_order():
    invoice = build_invoice(fake.customer(), fake.order(lines=3), coupon="SAVE15")
    assert invoice.discount == Decimal("15.00")
    assert invoice.total == invoice.subtotal - Decimal("15.00") + invoice.tax
