from __future__ import annotations

import pytest

from wanted.db.session import check_database


@pytest.mark.asyncio
async def test_database_connectivity_check_with_sqlite() -> None:
    result = await check_database("sqlite+aiosqlite:///:memory:")

    assert result.name == "database"
    assert result.status == "ok"
