from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


@dataclass(frozen=True)
class Money:
    amount: Decimal
    currency: str

    @classmethod
    def of(cls, amount: Decimal | str | int, currency: str) -> Money:
        if not currency or len(currency) != 3:
            raise ValueError("Currency must be a three-letter ISO code.")
        decimal_amount = Decimal(amount).quantize(CENT, rounding=ROUND_HALF_UP)
        return cls(amount=decimal_amount, currency=currency.upper())
