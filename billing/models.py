from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal


@dataclass(frozen=True)
class Customer:
    id: str
    name: str
    email: str
    region: str  # e.g. "US-CA", "DE", "GB"


@dataclass(frozen=True)
class LineItem:
    sku: str
    description: str
    unit_price: Decimal
    quantity: int

    @property
    def amount(self) -> Decimal:
        return self.unit_price * self.quantity


@dataclass
class Invoice:
    number: str
    customer: Customer
    lines: list[LineItem]
    invoice_date: date
    due_date: date
    subtotal: Decimal
    discount: Decimal
    tax: Decimal
    total: Decimal
    currency: str = "USD"
    coupon: str | None = None
    issued_at: datetime | None = None
    paid: bool = False
    notes: list[str] = field(default_factory=list)
