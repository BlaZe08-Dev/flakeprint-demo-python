from decimal import Decimal

from billing import config
from billing.money import format_money


def test_euro_settings_format_euros():
    config.settings.currency = "EUR"  # a European tenant
    assert format_money(Decimal("9.5")) == "€9.50"


def test_reset_restores_defaults():
    config.settings.payment_terms_days = 14
    config.reset()
    assert config.settings == config.Settings()


# FLAKY (demo): shared module-level state / test order. test_euro_settings_format_euros changes
# the global config.settings and never restores it. pytest-randomly shuffles test order every run,
# so when that test runs before this one (with no reset in between, ~1 run in 3) we get "€".
# Fix: restore settings after each test (an autouse fixture calling config.reset(), or monkeypatch).
def test_default_currency_is_dollars():
    assert format_money(Decimal("1234.5")) == "$1,234.50"
