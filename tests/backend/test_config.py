from __future__ import annotations

from wanted.core.config import Settings
from wanted.core.money import Money


def test_settings_parse_csv_values(monkeypatch) -> None:
    monkeypatch.setenv("API_CORS_ORIGINS", "http://localhost:3000,http://example.test")
    monkeypatch.setenv("API_TRUSTED_HOSTS", "localhost,example.test")

    settings = Settings()

    assert settings.api_cors_origins == ["http://localhost:3000", "http://example.test"]
    assert settings.api_trusted_hosts == ["localhost", "example.test"]


def test_money_uses_decimal_quantization() -> None:
    money = Money.of("10.005", "usd")

    assert str(money.amount) == "10.01"
    assert money.currency == "USD"
