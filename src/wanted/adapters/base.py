from __future__ import annotations

from typing import Protocol


class ExternalServiceAdapter(Protocol):
    name: str

    async def health(self) -> bool:
        """Return whether the adapter's backing service is reachable."""
