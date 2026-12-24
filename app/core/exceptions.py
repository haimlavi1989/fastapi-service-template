"""Domain exception hierarchy for uniform API error responses."""

from typing import Any


class AppError(Exception):
    def __init__(
        self,
        *,
        code: str,
        message: str,
        status_code: int,
        details: Any = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details


class NotFoundError(AppError):
    def __init__(self, message: str) -> None:
        super().__init__(code="NOT_FOUND", message=message, status_code=404)


class BadRequestError(AppError):
    def __init__(self, message: str) -> None:
        super().__init__(code="BAD_REQUEST", message=message, status_code=400)


class ServiceUnavailableError(AppError):
    def __init__(self, message: str) -> None:
        super().__init__(code="SERVICE_UNAVAILABLE", message=message, status_code=503)
