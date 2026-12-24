"""Business logic for Project resources."""

from app.core.exceptions import NotFoundError
from app.models.project import Project, ProjectStatus
from app.repositories.project import ProjectRepository
from app.schemas.common import SortOrder
from app.schemas.project import ProjectCreate, ProjectSortBy, ProjectUpdate


class ProjectService:
    def __init__(self, repo: ProjectRepository) -> None:
        self.repo = repo

    def create_project(self, payload: ProjectCreate) -> Project:
        return self.repo.create(
            name=payload.name,
            description=payload.description,
            status=payload.status,
        )

    def get_project(self, project_id: int) -> Project:
        project = self.repo.get_by_id(project_id)
        if project is None:
            raise NotFoundError(f"Project with id {project_id} not found")
        return project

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
        return self.repo.list_projects(
            status=status,
            search=search,
            sort_by=sort_by,
            order=order,
            page=page,
            page_size=page_size,
        )

    def update_project(self, project_id: int, payload: ProjectUpdate) -> Project:
        project = self.get_project(project_id)
        updates = payload.model_dump(exclude_unset=True)
        if not updates:
            return project
        return self.repo.update(project, updates)

    def delete_project(self, project_id: int) -> None:
        project = self.get_project(project_id)
        self.repo.delete(project)
