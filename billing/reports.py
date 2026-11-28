"""Revenue and receivables reports."""
from collections import defaultdict
from datetime import date
from decimal import Decimal

from billing.invoice import is_overdue
from billing.models import Invoice


def revenue_by_month(invoices: list[Invoice]) -> dict[str, Decimal]:
    out: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    for inv in invoices:
        out[inv.invoice_date.strftime("%Y-%m")] += inv.total
    return dict(sorted(out.items()))


def revenue_by_region(invoices: list[Invoice]) -> dict[str, Decimal]:
    out: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    for inv in invoices:
        out[inv.customer.region] += inv.total
    return dict(out)


def overdue(invoices: list[Invoice], today: date) -> list[Invoice]:
    return sorted((i for i in invoices if is_overdue(i, today)), key=lambda i: i.due_date)


def outstanding_total(invoices: list[Invoice]) -> Decimal:
    return sum((i.total for i in invoices if not i.paid), Decimal("0.00"))
