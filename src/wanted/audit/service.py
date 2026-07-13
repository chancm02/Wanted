from __future__ import annotations

from typing import Any
from uuid import UUID


class AuditRecorder:
    """Interface placeholder for future immutable audit recording."""

    async def record(
        self,
        *,
        event_type: str,
        actor_id: UUID | None,
        resource_type: str | None,
        resource_id: UUID | None,
        metadata: dict[str, Any],
    ) -> None:
        raise NotImplementedError
