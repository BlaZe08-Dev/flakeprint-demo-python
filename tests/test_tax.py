from decimal import Decimal

import pytest

from billing.tax import UnknownRegion, rate_for, tax_on


def test_california_sales_tax():
    assert tax_on(Decimal("100.00"), "US-CA") == Decimal("7.25")


def test_oregon_has_no_sales_tax():
    assert tax_on(Decimal("99.99"), "US-OR") == Decimal("0.00")


def test_german_vat_rounds_to_cents():
    assert tax_on(Decimal("10.01"), "DE") == Decimal("1.90")


def test_unknown_region_is_rejected():
    with pytest.raises(UnknownRegion):
        rate_for("XX")
