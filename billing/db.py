"""An in-memory stand-in for the invoice database.

Like a real database container, it boots in the background (replaying its write-ahead log)
and refuses connections until it is ready.
"""
import random
import threading
import time

from billing.models import Invoice


class NotReady(ConnectionError):
    pass


class FakeDatabase:
    def __init__(self) -> None:
        self._ready = threading.Event()
        self._rows: dict[str, Invoice] = {}
        self._lock = threading.Lock()
        self._rng = random.Random()

    def start(self) -> None:
        threading.Thread(target=self._boot, daemon=True).start()

    def _boot(self) -> None:
        time.sleep(self._rng.uniform(0.0, 0.10))  # WAL replay: 0-100 ms
        self._ready.set()

    def wait_ready(self, timeout: float = 5.0) -> None:
        if not self._ready.wait(timeout):
            raise NotReady("database did not become ready")

    def _check(self) -> None:
        if not self._ready.is_set():
            raise NotReady("connection refused: database is still starting")

    def save(self, invoice: Invoice) -> None:
        self._check()
        with self._lock:
            self._rows[invoice.number] = invoice

    def get(self, number: str) -> Invoice | None:
        self._check()
        return self._rows.get(number)

    def all(self) -> list[Invoice]:
        self._check()
        with self._lock:
            return list(self._rows.values())
