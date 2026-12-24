"""Repository for Task persistence operations."""

from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.task import Task, TaskStatus
from app.schemas.common import SortOrder
from app.schemas.task import TaskSortBy


class TaskRepository:
    SORT_COLUMNS = {
        TaskSortBy.ID: Task.id,
        TaskSortBy.TITLE: Task.title,
        TaskSortBy.STATUS: Task.status,
        TaskSortBy.PRIORITY: Task.priority,
        TaskSortBy.CREATED_AT: Task.created_at,
        TaskSortBy.UPDATED_AT: Task.updated_at,
    }

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        *,
        project_id: int,
        title: str,
        description: str | None,
        status: TaskStatus,
        priority: int,
    ) -> Task:
        task = Task(
            project_id=project_id,
            title=title,
            description=description,
            status=status.value,
            priority=priority,
        )
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return task

    def get_by_id(self, task_id: int) -> Task | None:
        return self.db.get(Task, task_id)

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
        stmt = select(Task)
        if project_id is not None:
            stmt = stmt.where(Task.project_id == project_id)
        if status is not None:
            stmt = stmt.where(Task.status == status.value)
        if priority is not None:
            stmt = stmt.where(Task.priority == priority)

        total_stmt = select(func.count()).select_from(stmt.subquery())
        total = self.db.scalar(total_stmt) or 0

        sort_column = self.SORT_COLUMNS[sort_by]
        order_clause = sort_column.asc() if order == SortOrder.ASC else sort_column.desc()

        offset = (page - 1) * page_size
        items_stmt = stmt.order_by(order_clause, Task.id.asc()).offset(offset).limit(page_size)
        items = list(self.db.scalars(items_stmt).all())
        return items, total

    def update(self, task: Task, updates: dict[str, Any]) -> Task:
        for field, value in updates.items():
            normalized = value.value if isinstance(value, TaskStatus) else value
            setattr(task, field, normalized)
        self.db.commit()
        self.db.refresh(task)
        return task

    def delete(self, task: Task) -> None:
        self.db.delete(task)
        self.db.commit()
