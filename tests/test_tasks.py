"""Integration tests for nested and direct Task CRUD endpoints."""

from collections.abc import Callable

from fastapi.testclient import TestClient

from app.models import Project, Task, TaskStatus


def test_create_project_task_and_errors(client: TestClient, sample_project: Project) -> None:
    response = client.post(
        f"/projects/{sample_project.id}/tasks",
        json={"title": "Build API", "description": "Initial setup", "priority": 5},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["project_id"] == sample_project.id
    assert data["title"] == "Build API"
    assert data["status"] == "todo"
    assert data["priority"] == 5

    missing_project = client.post("/projects/9999/tasks", json={"title": "Orphan"})
    assert missing_project.status_code == 404
    assert missing_project.json()["error"]["code"] == "NOT_FOUND"

    bad_priority = client.post(
        f"/projects/{sample_project.id}/tasks",
        json={"title": "Out of range", "priority": 10},
    )
    assert bad_priority.status_code == 422
    assert bad_priority.json()["error"]["code"] == "VALIDATION_ERROR"


def test_list_project_tasks_filter_sort_and_pagination(
    client: TestClient,
    sample_project: Project,
    task_factory: Callable[..., Task],
) -> None:
    task_factory(project_id=sample_project.id, title="Low", priority=1, status=TaskStatus.TODO)
    task_factory(project_id=sample_project.id, title="High", priority=5, status=TaskStatus.TODO)
    task_factory(project_id=sample_project.id, title="Done", priority=4, status=TaskStatus.DONE)

    response = client.get(
        f"/projects/{sample_project.id}/tasks",
        params={
            "status": "todo",
            "sort_by": "priority",
            "order": "desc",
            "page": 1,
            "page_size": 1,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert body["page"] == 1
    assert body["page_size"] == 1
    assert [item["title"] for item in body["items"]] == ["High"]

    missing_project = client.get("/projects/9999/tasks")
    assert missing_project.status_code == 404
    assert missing_project.json()["error"]["code"] == "NOT_FOUND"


def test_list_all_tasks_across_projects(
    client: TestClient,
    project_factory: Callable[..., Project],
    task_factory: Callable[..., Task],
) -> None:
    first = project_factory(name="First")
    second = project_factory(name="Second")
    task_factory(project_id=first.id, title="T1", priority=2, status=TaskStatus.IN_PROGRESS)
    task_factory(project_id=second.id, title="T2", priority=5, status=TaskStatus.IN_PROGRESS)
    task_factory(project_id=second.id, title="T3", priority=5, status=TaskStatus.DONE)

    response = client.get(
        "/tasks",
        params={"project_id": second.id, "priority": 5, "sort_by": "title", "order": "asc"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert [item["title"] for item in body["items"]] == ["T2", "T3"]


def test_get_update_and_delete_task(client: TestClient, sample_task: Task) -> None:
    get_resp = client.get(f"/tasks/{sample_task.id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["id"] == sample_task.id

    assert client.get("/tasks/9999").status_code == 404

    patch_resp = client.patch(
        f"/tasks/{sample_task.id}",
        json={"status": "in_progress", "priority": 4},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == "in_progress"
    assert patch_resp.json()["priority"] == 4

    assert client.patch("/tasks/9999", json={"priority": 2}).status_code == 404
    assert client.patch(f"/tasks/{sample_task.id}", json={"priority": 0}).status_code == 422

    delete_resp = client.delete(f"/tasks/{sample_task.id}")
    assert delete_resp.status_code == 204
    assert client.get(f"/tasks/{sample_task.id}").status_code == 404
    assert client.delete(f"/tasks/{sample_task.id}").status_code == 404
