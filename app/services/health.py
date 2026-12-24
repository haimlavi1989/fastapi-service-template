"""Health check service."""

from app.core.exceptions import ServiceUnavailableError
from app.repositories.health import HealthRepository
from app.schemas.health import HealthOut


class HealthService:
    def __init__(self, repo: HealthRepository) -> None:
        self.repo = repo

    def check_health(self) -> HealthOut:
        if not self.repo.check_connection():
            raise ServiceUnavailableError("Database is unavailable")
        return HealthOut(status="ok", database="ok")
