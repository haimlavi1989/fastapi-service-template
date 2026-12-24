"""Direct Task CRUD endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_task_service
from app.models.task import TaskStatus
from app.schemas.common import PaginatedResponse, SortOrder
from app.schemas.task import TaskOut, TaskSortBy, TaskUpdate
from app.services.task import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=PaginatedResponse[TaskOut])
def list_tasks(
    service: Annotated[TaskService, Depends(get_task_service)],
    project_id: Annotated[int | None, Query(ge=1)] = None,
    status_filter: Annotated[TaskStatus | None, Query(alias="status")] = None,
    priority: Annotated[int | None, Query(ge=1, le=5)] = None,
    sort_by: TaskSortBy = TaskSortBy.ID,
    order: SortOrder = SortOrder.ASC,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedResponse[TaskOut]:
    items, total = service.list_tasks(
        project_id=project_id,
        status=status_filter,
        priority=priority,
        sort_by=sort_by,
        order=order,
        page=page,
        page_size=page_size,
    )
    return PaginatedResponse[TaskOut](
        items=[TaskOut.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{task_id}", response_model=TaskOut)
def get_task(
    task_id: int,
    service: Annotated[TaskService, Depends(get_task_service)],
) -> TaskOut:
    task = service.get_task(task_id)
    return TaskOut.model_validate(task)


@router.patch("/{task_id}", response_model=TaskOut)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    service: Annotated[TaskService, Depends(get_task_service)],
) -> TaskOut:
    task = service.update_task(task_id, payload)
    return TaskOut.model_validate(task)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    service: Annotated[TaskService, Depends(get_task_service)],
) -> None:
    service.delete_task(task_id)
