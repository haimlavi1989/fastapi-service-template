"""Repository for Project persistence operations."""

from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.project import Project, ProjectStatus
from app.schemas.common import SortOrder
from app.schemas.project import ProjectSortBy


class ProjectRepository:
    SORT_COLUMNS = {
        ProjectSortBy.ID: Project.id,
        ProjectSortBy.NAME: Project.name,
        ProjectSortBy.STATUS: Project.status,
        ProjectSortBy.CREATED_AT: Project.created_at,
        ProjectSortBy.UPDATED_AT: Project.updated_at,
    }

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        *,
        name: str,
        description: str | None,
        status: ProjectStatus,
    ) -> Project:
        project = Project(
            name=name,
            description=description,
            status=status.value,
        )
        self.db.add(project)
        self.db.commit()
        self.db.refresh(project)
        return project

    def get_by_id(self, project_id: int) -> Project | None:
        return self.db.get(Project, project_id)

    def list_projects(
        self,
        *,
        status: ProjectStatus | None,
        search: str | None,
        sort_by: ProjectSortBy,
        order: SortOrder,
        page: int,
        page_size: int,
    ) -> tuple[list[Project], int]:
        stmt = select(Project)
        if status is not None:
            stmt = stmt.where(Project.status == status.value)
        if search:
            stmt = stmt.where(Project.name.ilike(f"%{search}%"))

        total_stmt = select(func.count()).select_from(stmt.subquery())
        total = self.db.scalar(total_stmt) or 0

        sort_column = self.SORT_COLUMNS[sort_by]
        order_clause = sort_column.asc() if order == SortOrder.ASC else sort_column.desc()

        offset = (page - 1) * page_size
        items_stmt = stmt.order_by(order_clause, Project.id.asc()).offset(offset).limit(page_size)
        items = list(self.db.scalars(items_stmt).all())
        return items, total

    def update(self, project: Project, updates: dict[str, Any]) -> Project:
        for field, value in updates.items():
            normalized = value.value if isinstance(value, ProjectStatus) else value
            setattr(project, field, normalized)
        self.db.commit()
        self.db.refresh(project)
        return project

    def delete(self, project: Project) -> None:
        self.db.delete(project)
        self.db.commit()
