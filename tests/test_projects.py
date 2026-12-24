"""Integration tests for Project CRUD endpoints."""

from collections.abc import Callable

from fastapi.testclient import TestClient

from app.models import Project, ProjectStatus, Task


def test_create_project_success(client: TestClient) -> None:
    response = client.post(
        "/projects",
        json={"name": "Apollo", "description": "Core platform", "status": "active"},
    )

    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["name"] == "Apollo"
    assert data["description"] == "Core platform"
    assert data["status"] == "active"
    assert "created_at" in data
    assert "updated_at" in data


def test_create_project_validation_error(client: TestClient) -> None:
    response = client.post("/projects", json={"name": "   ", "status": "invalid"})

    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "VALIDATION_ERROR"
    assert body["error"]["message"] == "Request validation failed"
    assert isinstance(body["error"]["details"], list)
    assert len(body["error"]["details"]) >= 1


def test_get_project_and_errors(client: TestClient, sample_project: Project) -> None:
    ok_resp = client.get(f"/projects/{sample_project.id}")
    assert ok_resp.status_code == 200
    assert ok_resp.json()["name"] == sample_project.name

    missing_resp = client.get("/projects/9999")
    assert missing_resp.status_code == 404
    assert missing_resp.json()["error"]["code"] == "NOT_FOUND"

    bad_id_resp = client.get("/projects/not-an-int")
    assert bad_id_resp.status_code == 422
    assert bad_id_resp.json()["error"]["code"] == "VALIDATION_ERROR"


def test_list_projects_filter_sort_and_pagination(
    client: TestClient,
    project_factory: Callable[..., Project],
) -> None:
    project_factory(name="Gamma", status=ProjectStatus.ACTIVE)
    project_factory(name="Alpha", status=ProjectStatus.ACTIVE)
    project_factory(name="Beta", status=ProjectStatus.ARCHIVED)

    filtered = client.get(
        "/projects",
        params={"status": "active", "sort_by": "name", "order": "asc", "page": 1, "page_size": 1},
    )
    assert filtered.status_code == 200
    body = filtered.json()
    assert body["total"] == 2
    assert body["page"] == 1
    assert body["page_size"] == 1
    assert [item["name"] for item in body["items"]] == ["Alpha"]

    page_two = client.get(
        "/projects",
        params={"status": "active", "sort_by": "name", "order": "asc", "page": 2, "page_size": 1},
    )
    assert page_two.status_code == 200
    assert [item["name"] for item in page_two.json()["items"]] == ["Gamma"]

    searched = client.get("/projects", params={"search": "bet"})
    assert searched.status_code == 200
    assert searched.json()["total"] == 1
    assert searched.json()["items"][0]["name"] == "Beta"


def test_update_project_and_errors(client: TestClient, sample_project: Project) -> None:
    response = client.patch(
        f"/projects/{sample_project.id}",
        json={"status": "archived"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "archived"
    assert data["name"] == sample_project.name

    missing = client.patch("/projects/9999", json={"name": "Ghost"})
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "NOT_FOUND"

    invalid = client.patch(f"/projects/{sample_project.id}", json={"name": "   "})
    assert invalid.status_code == 422
    assert invalid.json()["error"]["code"] == "VALIDATION_ERROR"


def test_delete_project_cascades_tasks(
    client: TestClient,
    sample_project: Project,
    sample_task: Task,
) -> None:
    delete_resp = client.delete(f"/projects/{sample_project.id}")
    assert delete_resp.status_code == 204

    assert client.get(f"/projects/{sample_project.id}").status_code == 404
    assert client.get(f"/tasks/{sample_task.id}").status_code == 404

    delete_again = client.delete(f"/projects/{sample_project.id}")
    assert delete_again.status_code == 404
    assert delete_again.json()["error"]["code"] == "NOT_FOUND"
