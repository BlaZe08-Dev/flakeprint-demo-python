"""Receipt e-mails, sent from a background worker thread so checkout never waits on SMTP."""
import queue
import random
import threading
import time
from dataclasses import dataclass

from billing.models import Invoice
from billing.money import format_money


@dataclass(frozen=True)
class Email:
    to: str
    subject: str
    body: str


class FakeMailer:
    """Stands in for an SMTP client. Network latency varies from 10 to 100 ms per message."""

    def __init__(self) -> None:
        self.outbox: list[Email] = []
        self._rng = random.Random()

    def send(self, email: Email) -> None:
        time.sleep(self._rng.uniform(0.01, 0.10))
        self.outbox.append(email)


class ReceiptNotifier:
    def __init__(self, mailer: FakeMailer) -> None:
        self.mailer = mailer
        self._queue: queue.Queue[Email | None] = queue.Queue()
        self._worker = threading.Thread(target=self._run, daemon=True)
        self._worker.start()

    def _run(self) -> None:
        while (email := self._queue.get()) is not None:
            try:
                self.mailer.send(email)
            finally:
                self._queue.task_done()
        self._queue.task_done()

    def send_receipt(self, invoice: Invoice) -> None:
        """Queue the receipt and return immediately."""
        self._queue.put(Email(
            to=invoice.customer.email,
            subject=f"Receipt for {invoice.number}",
            body=f"Thanks {invoice.customer.name}! We received {format_money(invoice.total, invoice.currency)}.",
        ))

    def flush(self, timeout: float = 5.0) -> None:
        """Block until every queued e-mail has been handed to the mailer."""
        deadline = time.monotonic() + timeout
        while self._queue.unfinished_tasks:
            if time.monotonic() > deadline:
                raise TimeoutError("mail queue did not drain")
            time.sleep(0.005)

    def close(self) -> None:
        self._queue.put(None)
        self._worker.join(timeout=5)
