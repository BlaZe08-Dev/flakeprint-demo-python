import time
from datetime import date
from decimal import Decimal

import pytest

from billing.db import FakeDatabase, NotReady
from billing.invoice import build_invoice
from billing.models import Customer
from billing.reports import outstanding_total, overdue, revenue_by_month, revenue_by_region


@pytest.fixture
def stored(db, customer, lines):
    uk = Customer(id="c-2", name="Alan Turing", email="alan@example.com", region="GB")
    for c, d in [(customer, date(2026, 1, 5)), (customer, date(2026, 1, 20)), (uk, date(2026, 2, 3))]:
        db.save(build_invoice(c, lines, invoice_date=d))
    return db.all()


def test_revenue_by_month(stored):
    assert revenue_by_month(stored) == {"2026-01": Decimal("182.28"), "2026-02": Decimal("101.98")}


def test_revenue_by_region(stored):
    assert revenue_by_region(stored) == {"US-CA": Decimal("182.28"), "GB": Decimal("101.98")}


def test_overdue_sorted_by_due_date(stored):
    late = overdue(stored, date(2026, 3, 1))
    assert [i.invoice_date for i in late] == [date(2026, 1, 5), date(2026, 1, 20)]


def test_paid_invoices_are_not_outstanding(stored):
    stored[0].paid = True
    assert outstanding_total(stored) == Decimal("193.12")


def test_database_refuses_connections_while_booting():
    with pytest.raises(NotReady):
        FakeDatabase().save(None)


@pytest.fixture
def quick_db():
    database = FakeDatabase()
    database.start()
    time.sleep(0.075)  # "it boots in ~50 ms"
    return database


# FLAKY (demo): fixture "not ready yet" race. quick_db sleeps a fixed 75 ms instead of waiting for
# the database to finish booting (0-100 ms), so ~1 run in 4 the first query is refused.
# Fix: call database.wait_ready() in the fixture (as the `db` fixture in conftest.py does).
def test_saved_invoice_can_be_read_back(quick_db, customer, lines):
    inv = build_invoice(customer, lines)
    quick_db.save(inv)
    assert quick_db.get(inv.number) is inv
