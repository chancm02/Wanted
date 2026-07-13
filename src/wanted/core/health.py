from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class HealthCheckResult:
    name: str
    status: str
    detail: str

    @classmethod
    def ok(cls, name: str, detail: str) -> HealthCheckResult:
        return cls(name=name, status="ok", detail=detail)

    @classmethod
    def failed(cls, name: str, detail: str) -> HealthCheckResult:
        return cls(name=name, status="failed", detail=detail)
