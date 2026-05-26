"""
Lesson 3 — API tests with FastAPI TestClient.

Tests the HTTP layer: status codes, JSON bodies, query params.
Uses the `client` fixture — same in-memory DB as Lesson 2, but via routes.

Run:
    pytest tests/api/test_tasks_api.py -v
    pytest -m api -v
"""

import pytest


def _post_task(client, title: str, **kwargs):
    body = {"title": title, **kwargs}
    return client.post("/api/tasks", json=body)


# --- POST /api/tasks ---


@pytest.mark.api
def test_create_task_returns_201_and_json(client):
    response = _post_task(client, "Write API tests", priority="high", description="Lesson 3")

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Write API tests"
    assert data["priority"] == "high"
    assert data["description"] == "Lesson 3"
    assert data["completed"] is False
    assert "id" in data
    assert "created_at" in data


@pytest.mark.api
def test_create_task_rejects_blank_title_with_422(client):
    """Pydantic validates the request body before our service runs."""
    response = _post_task(client, "   ")

    assert response.status_code == 422
    errors = response.json()["detail"]
    assert any("title" in str(err).lower() for err in errors)


@pytest.mark.api
def test_create_task_rejects_invalid_priority_with_422(client):
    response = _post_task(client, "Valid title", priority="urgent")

    assert response.status_code == 422


# --- GET /api/tasks ---


@pytest.mark.api
def test_list_tasks_returns_array(client):
    _post_task(client, "Task A")
    _post_task(client, "Task B")

    response = client.get("/api/tasks")

    assert response.status_code == 200
    assert len(response.json()) == 2


@pytest.mark.api
def test_list_tasks_filters_by_status_query(client):
    created = _post_task(client, "Will complete")
    client.post(f"/api/tasks/{created.json()['id']}/toggle")

    open_resp = client.get("/api/tasks", params={"status": "open"})
    done_resp = client.get("/api/tasks", params={"status": "done"})

    assert len(open_resp.json()) == 0
    assert len(done_resp.json()) == 1
    assert done_resp.json()[0]["title"] == "Will complete"


@pytest.mark.api
def test_list_tasks_invalid_priority_filter_returns_400(client):
    response = client.get("/api/tasks", params={"priority": "urgent"})

    assert response.status_code == 400
    assert "urgent" in response.json()["detail"]


# --- GET /api/tasks/stats ---


@pytest.mark.api
def test_stats_endpoint_returns_counts(client):
    _post_task(client, "Open high", priority="high")
    done = _post_task(client, "Done", priority="low")
    client.post(f"/api/tasks/{done.json()['id']}/toggle")

    response = client.get("/api/tasks/stats")

    assert response.status_code == 200
    stats = response.json()
    assert stats == {
        "total": 2,
        "open": 1,
        "completed": 1,
        "high_priority_open": 1,
    }


# --- GET /api/tasks/{id} ---


@pytest.mark.api
def test_get_task_returns_single_resource(client):
    created = _post_task(client, "Fetch me")
    task_id = created.json()["id"]

    response = client.get(f"/api/tasks/{task_id}")

    assert response.status_code == 200
    assert response.json()["title"] == "Fetch me"


@pytest.mark.api
def test_get_missing_task_returns_404(client):
    response = client.get("/api/tasks/99999")

    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


# --- PATCH /api/tasks/{id} ---


@pytest.mark.api
def test_patch_task_updates_fields(client):
    created = _post_task(client, "Old title")
    task_id = created.json()["id"]

    response = client.patch(
        f"/api/tasks/{task_id}",
        json={"title": "New title", "completed": True},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "New title"
    assert data["completed"] is True
    assert data["completed_at"] is not None


@pytest.mark.api
def test_patch_missing_task_returns_404(client):
    response = client.patch("/api/tasks/99999", json={"title": "Ghost"})

    assert response.status_code == 404


@pytest.mark.api
def test_patch_blank_title_returns_400(client):
    created = _post_task(client, "Has title")
    task_id = created.json()["id"]

    response = client.patch(f"/api/tasks/{task_id}", json={"title": "   "})

    assert response.status_code == 400
    assert "blank" in response.json()["detail"].lower()


@pytest.mark.api
def test_toggle_missing_task_returns_404(client):
    response = client.post("/api/tasks/99999/toggle")

    assert response.status_code == 404


# --- POST /api/tasks/{id}/toggle ---


@pytest.mark.api
def test_toggle_task_flips_completed(client):
    created = _post_task(client, "Toggle me")
    task_id = created.json()["id"]

    first = client.post(f"/api/tasks/{task_id}/toggle")
    second = client.post(f"/api/tasks/{task_id}/toggle")

    assert first.status_code == 200
    assert first.json()["completed"] is True
    assert second.json()["completed"] is False


# --- DELETE /api/tasks/{id} ---


@pytest.mark.api
def test_delete_task_returns_204(client):
    created = _post_task(client, "Delete me")
    task_id = created.json()["id"]

    delete = client.delete(f"/api/tasks/{task_id}")
    get_after = client.get(f"/api/tasks/{task_id}")

    assert delete.status_code == 204
    assert delete.content == b""
    assert get_after.status_code == 404


@pytest.mark.api
def test_delete_missing_task_returns_404(client):
    response = client.delete("/api/tasks/99999")

    assert response.status_code == 404
