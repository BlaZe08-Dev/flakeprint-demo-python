from decimal import Decimal

import pytest

from billing.db import FakeDatabase
from billing.models import Customer, LineItem
from billing.notifier import FakeMailer, ReceiptNotifier


@pytest.fixture
def customer():
    return Customer(id="c-1", name="Ada Lovelace", email="ada@example.com", region="US-CA")


@pytest.fixture
def lines():
    return [
        LineItem("WID-S", "Small widget", Decimal("19.99"), 2),
        LineItem("GIZ-1", "Gizmo", Decimal("45.00"), 1),
    ]


@pytest.fixture
def db():
    database = FakeDatabase()
    database.start()
    database.wait_ready()
    return database


@pytest.fixture
def mailer():
    return FakeMailer()


@pytest.fixture
def notifier(mailer):
    n = ReceiptNotifier(mailer)
    yield n
    n.close()
