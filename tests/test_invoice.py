from datetime import date, datetime, timezone
from decimal import Decimal

import pytest

from billing.invoice import build_invoice, finalize, is_overdue
from billing.models import LineItem


def test_invoice_totals(customer, lines):
    inv = build_invoice(customer, lines, invoice_date=date(2026, 3, 1))
    assert inv.subtotal == Decimal("84.98")
    assert inv.tax == Decimal("6.16")
    assert inv.total == Decimal("91.14")


def test_coupon_is_applied_before_tax(customer, lines):
    inv = build_invoice(customer, lines, coupon="WELCOME10", invoice_date=date(2026, 3, 1))
    assert inv.discount == Decimal("8.50")
    assert inv.tax == Decimal("5.54")
    assert inv.total == Decimal("82.02")


def test_due_date_uses_payment_terms(customer, lines):
    inv = build_invoice(customer, lines, invoice_date=date(2026, 1, 15))
    assert inv.due_date == date(2026, 2, 14)


def test_invoice_numbers_are_unique(customer, lines):
    numbers = {build_invoice(customer, lines).number for _ in range(50)}
    assert len(numbers) == 50


def test_empty_invoice_is_rejected(customer):
    with pytest.raises(ValueError):
        build_invoice(customer, [])


def test_zero_quantity_is_rejected(customer):
    with pytest.raises(ValueError):
        build_invoice(customer, [LineItem("WID-S", "Small widget", Decimal("1"), 0)])


def test_overdue_only_after_due_date(customer, lines):
    inv = build_invoice(customer, lines, invoice_date=date(2026, 1, 1))
    assert not is_overdue(inv, date(2026, 1, 31))
    assert is_overdue(inv, date(2026, 2, 1))
    inv.paid = True
    assert not is_overdue(inv, date(2026, 2, 1))


# FLAKY (demo): clock boundary. The test reads the clock before finalize(), which renders for
# ~300 ms and then stamps issued_at at second precision; whenever a second ticks over during
# rendering the two timestamps differ (the same bug as a date check that runs across midnight).
# Fix: inject a clock (or freeze time) and compare against that fixed instant.
def test_finalize_stamps_issue_time(customer, lines):
    expected = datetime.now(timezone.utc).replace(microsecond=0)
    inv = finalize(build_invoice(customer, lines))
    assert inv.issued_at == expected
