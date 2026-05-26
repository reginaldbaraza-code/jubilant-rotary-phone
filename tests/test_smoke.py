"""Quick smoke checks — full API coverage lives in tests/api/test_tasks_api.py."""

import pytest


@pytest.mark.api
def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.api
def test_create_and_list_task_via_api(client):
    create = client.post(
        "/api/tasks",
        json={"title": "Write unit tests", "priority": "high"},
    )
    assert create.status_code == 201
    task_id = create.json()["id"]

    listed = client.get("/api/tasks")
    assert listed.status_code == 200
    titles = [t["title"] for t in listed.json()]
    assert "Write unit tests" in titles

    fetched = client.get(f"/api/tasks/{task_id}")
    assert fetched.json()["priority"] == "high"
