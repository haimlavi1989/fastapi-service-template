"""Project CRUD and nested Task endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_project_service, get_task_service
from app.models.project import ProjectStatus
from app.models.task import TaskStatus
from app.schemas.common import PaginatedResponse, SortOrder
from app.schemas.project import ProjectCreate, ProjectOut, ProjectSortBy, ProjectUpdate
from app.schemas.task import TaskCreate, TaskOut, TaskSortBy
from app.services.project import ProjectService
from app.services.task import TaskService

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    service: Annotated[ProjectService, Depends(get_project_service)],
) -> ProjectOut:
    project = service.create_project(payload)
    return ProjectOut.model_validate(project)


@router.get("", response_model=PaginatedResponse[ProjectOut])
def list_projects(
    service: Annotated[ProjectService, Depends(get_project_service)],
    status_filter: Annotated[ProjectStatus | None, Query(alias="status")] = None,
    search: Annotated[str | None, Query(min_length=1, max_length=200)] = None,
    sort_by: ProjectSortBy = ProjectSortBy.ID,
    order: SortOrder = SortOrder.ASC,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedResponse[ProjectOut]:
    items, total = service.list_projects(
        status=status_filter,
        search=search,
        sort_by=sort_by,
        order=order,
        page=page,
        page_size=page_size,
    )
    return PaginatedResponse[ProjectOut](
        items=[ProjectOut.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(
    project_id: int,
    service: Annotated[ProjectService, Depends(get_project_service)],
) -> ProjectOut:
    project = service.get_project(project_id)
    return ProjectOut.model_validate(project)


@router.patch("/{project_id}", response_model=ProjectOut)
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    service: Annotated[ProjectService, Depends(get_project_service)],
) -> ProjectOut:
    project = service.update_project(project_id, payload)
    return ProjectOut.model_validate(project)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int,
    service: Annotated[ProjectService, Depends(get_project_service)],
) -> None:
    service.delete_project(project_id)


@router.post(
    "/{project_id}/tasks",
    response_model=TaskOut,
    status_code=status.HTTP_201_CREATED,
    tags=["tasks"],
)
def create_project_task(
    project_id: int,
    payload: TaskCreate,
    service: Annotated[TaskService, Depends(get_task_service)],
) -> TaskOut:
    task = service.create_task(project_id, payload)
    return TaskOut.model_validate(task)


@router.get(
    "/{project_id}/tasks",
    response_model=PaginatedResponse[TaskOut],
    tags=["tasks"],
)
def list_project_tasks(
    project_id: int,
    service: Annotated[TaskService, Depends(get_task_service)],
    status_filter: Annotated[TaskStatus | None, Query(alias="status")] = None,
    priority: Annotated[int | None, Query(ge=1, le=5)] = None,
    sort_by: TaskSortBy = TaskSortBy.ID,
    order: SortOrder = SortOrder.ASC,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedResponse[TaskOut]:
    items, total = service.list_project_tasks(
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
