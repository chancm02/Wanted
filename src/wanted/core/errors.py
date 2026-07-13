from __future__ import annotations


class AppError(Exception):
    """Application-level error that can be safely returned to API callers."""

    def __init__(self, message: str, *, code: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code
