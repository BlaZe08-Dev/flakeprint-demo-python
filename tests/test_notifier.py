import time
from datetime import date

from billing.invoice import build_invoice


def test_receipt_subject_and_recipient(notifier, mailer, customer, lines):
    inv = build_invoice(customer, lines, invoice_date=date(2026, 3, 1))
    notifier.send_receipt(inv)
    notifier.flush()
    [email] = mailer.outbox
    assert email.to == "ada@example.com"
    assert email.subject == f"Receipt for {inv.number}"
    assert "$91.14" in email.body


def test_receipts_are_sent_in_order(notifier, mailer, customer, lines):
    invoices = [build_invoice(customer, lines) for _ in range(3)]
    for inv in invoices:
        notifier.send_receipt(inv)
    notifier.flush()
    assert [e.subject for e in mailer.outbox] == [f"Receipt for {i.number}" for i in invoices]


def test_send_receipt_does_not_block(notifier, customer, lines):
    start = time.monotonic()
    notifier.send_receipt(build_invoice(customer, lines))
    assert time.monotonic() - start < 0.01


# FLAKY (demo): background thread vs a fixed sleep. The receipt is sent by a worker thread and
# the mailer takes 10-100 ms; the test waits a fixed 80 ms, so ~1 run in 4 the outbox is still empty.
# Fix: wait for the work to finish (notifier.flush()) instead of sleeping.
def test_receipt_is_sent_after_checkout(notifier, mailer, customer, lines):
    notifier.send_receipt(build_invoice(customer, lines))
    time.sleep(0.08)
    assert len(mailer.outbox) == 1
