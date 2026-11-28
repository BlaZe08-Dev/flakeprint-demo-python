"""Build and finalize invoices."""
import itertools
import time
from datetime import date, datetime, timedelta, timezone

from billing import config
from billing.discounts import discount_for
from billing.models import Customer, Invoice, LineItem
from billing.money import to_money
from billing.tax import tax_on

_numbers = itertools.count(1)

# Rendering the PDF and signing it takes a few hundred ms in production; simulated here.
RENDER_SECONDS = 0.3


def build_invoice(customer: Customer, lines: list[LineItem], coupon: str | None = None,
                  invoice_date: date | None = None, currency: str = "USD") -> Invoice:
    if not lines:
        raise ValueError("an invoice needs at least one line")
    if any(line.quantity <= 0 for line in lines):
        raise ValueError("quantities must be positive")
    invoice_date = invoice_date or date.today()
    subtotal = to_money(sum(line.amount for line in lines))
    discount = discount_for(coupon, subtotal)
    tax = tax_on(subtotal - discount, customer.region)
    return Invoice(
        number=f"INV-{next(_numbers):05d}",
        customer=customer,
        lines=list(lines),
        invoice_date=invoice_date,
        due_date=invoice_date + timedelta(days=config.settings.payment_terms_days),
        subtotal=subtotal,
        discount=discount,
        tax=tax,
        total=subtotal - discount + tax,
        currency=currency,
        coupon=coupon,
    )


def finalize(invoice: Invoice) -> Invoice:
    """Render the PDF, then stamp the issue time (stored with second precision)."""
    time.sleep(RENDER_SECONDS)
    invoice.issued_at = datetime.now(timezone.utc).replace(microsecond=0)
    return invoice


def is_overdue(invoice: Invoice, today: date) -> bool:
    return not invoice.paid and today > invoice.due_date
