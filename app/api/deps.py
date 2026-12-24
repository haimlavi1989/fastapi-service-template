"""FastAPI dependency wiring for service instances."""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.health import HealthRepository
from app.repositories.project import ProjectRepository
from app.repositories.task import TaskRepository
from app.services.health import HealthService
from app.services.project import ProjectService
from app.services.task import TaskService

DbSession = Annotated[Session, Depends(get_db)]


def get_health_service(db: DbSession) -> HealthService:
    return HealthService(HealthRepository(db))


def get_project_service(db: DbSession) -> ProjectService:
    return ProjectService(ProjectRepository(db))


def get_task_service(db: DbSession) -> TaskService:
    return TaskService(TaskRepository(db), ProjectRepository(db))
