"""Business logic for Task resources."""

from app.core.exceptions import NotFoundError
from app.models.task import Task, TaskStatus
from app.repositories.project import ProjectRepository
from app.repositories.task import TaskRepository
from app.schemas.common import SortOrder
from app.schemas.task import TaskCreate, TaskSortBy, TaskUpdate


class TaskService:
    def __init__(
        self,
        task_repo: TaskRepository,
        project_repo: ProjectRepository,
    ) -> None:
        self.task_repo = task_repo
        self.project_repo = project_repo

    def _ensure_project_exists(self, project_id: int) -> None:
        if self.project_repo.get_by_id(project_id) is None:
            raise NotFoundError(f"Project with id {project_id} not found")

    def create_task(self, project_id: int, payload: TaskCreate) -> Task:
        self._ensure_project_exists(project_id)
        return self.task_repo.create(
            project_id=project_id,
            title=payload.title,
            description=payload.description,
            status=payload.status,
            priority=payload.priority,
        )

    def list_project_tasks(
        self,
        *,
        project_id: int,
        status: TaskStatus | None,
        priority: int | None,
        sort_by: TaskSortBy,
        order: SortOrder,
        page: int,
        page_size: int,
    ) -> tuple[list[Task], int]:
        self._ensure_project_exists(project_id)
        return self.task_repo.list_tasks(
            project_id=project_id,
            status=status,
            priority=priority,
            sort_by=sort_by,
            order=order,
            page=page,
            page_size=page_size,
        )

    def list_tasks(
        self,
        *,
        project_id: int | None,
        status: TaskStatus | None,
        priority: int | None,
        sort_by: TaskSortBy,
        order: SortOrder,
        page: int,
        page_size: int,
    ) -> tuple[list[Task], int]:
        return self.task_repo.list_tasks(
            project_id=project_id,
            status=status,
            priority=priority,
            sort_by=sort_by,
            order=order,
            page=page,
            page_size=page_size,
        )

    def get_task(self, task_id: int) -> Task:
        task = self.task_repo.get_by_id(task_id)
        if task is None:
            raise NotFoundError(f"Task with id {task_id} not found")
        return task

    def update_task(self, task_id: int, payload: TaskUpdate) -> Task:
        task = self.get_task(task_id)
        updates = payload.model_dump(exclude_unset=True)
        if not updates:
            return task
        return self.task_repo.update(task, updates)

    def delete_task(self, task_id: int) -> None:
        task = self.get_task(task_id)
        self.task_repo.delete(task)
