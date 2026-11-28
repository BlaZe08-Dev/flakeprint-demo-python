"""Faker-style test data: plausible customers and orders."""
import random
import uuid
from decimal import Decimal

from billing.models import Customer, LineItem

_rng = random.Random()  # its own generator, seeded from the OS at import

FIRST = ["Ada", "Grace", "Linus", "Margaret", "Ken", "Barbara", "Dennis", "Frances"]
LAST = ["Lovelace", "Hopper", "Torvalds", "Hamilton", "Thompson", "Liskov", "Ritchie", "Allen"]
PRODUCTS = [("WID-S", "Small widget"), ("WID-L", "Large widget"), ("GIZ-1", "Gizmo"),
            ("SPR-9", "Sprocket pack"), ("CBL-2", "Cable kit")]


def customer(region: str = "US-CA") -> Customer:
    first, last = _rng.choice(FIRST), _rng.choice(LAST)
    return Customer(id=str(uuid.uuid4()), name=f"{first} {last}",
                    email=f"{first}.{last}@example.com".lower(), region=region)


def line_item() -> LineItem:
    sku, desc = _rng.choice(PRODUCTS)
    price = Decimal(str(round(_rng.uniform(4, 25), 2)))
    return LineItem(sku=sku, description=desc, unit_price=price, quantity=_rng.randint(1, 3))


def order(lines: int = 3) -> list[LineItem]:
    return [line_item() for _ in range(lines)]
