"""Process-wide billing settings (a module-level singleton, like many real config modules)."""
from dataclasses import dataclass


@dataclass
class Settings:
    currency: str = "USD"
    payment_terms_days: int = 30
    company_name: str = "Acme Widgets Ltd"


settings = Settings()


def reset() -> None:
    """Restore the defaults (used at startup and by tests that change settings)."""
    settings.__init__()
