"""Pytest fixtures wired to a real PostgreSQL test database."""

import os
from collections.abc import Callable, Generator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.core.database import get_db
from app.main import app
from app.models import Base, Project, ProjectStatus, Task, TaskStatus
from app.repositories.project import ProjectRepository
from app.repositories.task import TaskRepository

ROOT_DIR = Path(__file__).resolve().parents[1]


def _normalize_url(url: str) -> str:
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+psycopg://", 1)
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url


TEST_DATABASE_URL = _normalize_url(
    os.getenv(
        "TEST_DATABASE_URL",
        "postgresql+psycopg://postgres:postgres@localhost:5433/app_test_db",
    )
)


@pytest.fixture(scope="session", autouse=True)
def apply_migrations() -> Generator[None, None, None]:
    alembic_cfg = Config(str(ROOT_DIR / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(ROOT_DIR / "alembic"))
    alembic_cfg.set_main_option("sqlalchemy.url", TEST_DATABASE_URL)
    command.upgrade(alembic_cfg, "head")
    yield


@pytest.fixture(scope="session")
def test_engine() -> Generator[Engine, None, None]:
    engine = create_engine(TEST_DATABASE_URL, pool_pre_ping=True)
    yield engine
    engine.dispose()


@pytest.fixture(scope="function", autouse=True)
def clean_db(test_engine: Engine) -> Generator[None, None, None]:
    def _truncate_all() -> None:
        table_names = ", ".join(table.name for table in reversed(Base.metadata.sorted_tables))
        if table_names:
            with test_engine.begin() as conn:
                conn.execute(text(f"TRUNCATE TABLE {table_names} RESTART IDENTITY CASCADE"))

    _truncate_all()
    yield
    _truncate_all()


@pytest.fixture(scope="function")
def db_session(test_engine: Engine) -> Generator[Session, None, None]:
    testing_session_local = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )
    session = testing_session_local()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(scope="function")
def client(test_engine: Engine) -> Generator[TestClient, None, None]:
    testing_session_local = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )

    def override_get_db() -> Generator[Session, None, None]:
        db = testing_session_local()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def project_factory(db_session: Session) -> Callable[..., Project]:
    repo = ProjectRepository(db_session)

    def _create(
        *,
        name: str = "Sample Project",
        description: str | None = "Sample description",
        status: ProjectStatus = ProjectStatus.ACTIVE,
    ) -> Project:
        return repo.create(name=name, description=description, status=status)

    return _create


@pytest.fixture
def task_factory(db_session: Session) -> Callable[..., Task]:
    repo = TaskRepository(db_session)

    def _create(
        *,
        project_id: int,
        title: str = "Sample Task",
        description: str | None = "Task details",
        status: TaskStatus = TaskStatus.TODO,
        priority: int = 3,
    ) -> Task:
        return repo.create(
            project_id=project_id,
            title=title,
            description=description,
            status=status,
            priority=priority,
        )

    return _create


@pytest.fixture
def sample_project(project_factory: Callable[..., Project]) -> Project:
    return project_factory()


@pytest.fixture
def sample_task(
    sample_project: Project,
    task_factory: Callable[..., Task],
) -> Task:
    return task_factory(project_id=sample_project.id)
