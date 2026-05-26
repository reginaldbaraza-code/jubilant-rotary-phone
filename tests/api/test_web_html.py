"""
Lesson 4 (bonus) — HTML routes via TestClient raise web.py coverage.

Playwright (Lesson 5) tests the same flows in a real browser.
These tests prove forms work without launching Chromium.
"""

import pytest


@pytest.mark.api
def test_home_page_renders_task_board(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "Task Board" in response.text
    assert 'data-testid="create-task-form"' in response.text


@pytest.mark.api
def test_create_task_via_html_form_redirects(client):
    response = client.post(
        "/tasks",
        data={"title": "From HTML form", "description": "via TestClient", "priority": "low"},
        follow_redirects=False,
    )

    assert response.status_code == 303
    assert "success" in response.headers["location"].lower()

    home = client.get("/")
    assert "From HTML form" in home.text


@pytest.mark.api
def test_task_detail_page_for_existing_task(client):
    created = client.post("/api/tasks", json={"title": "Detail page"})
    task_id = created.json()["id"]

    response = client.get(f"/tasks/{task_id}")

    assert response.status_code == 200
    assert "Detail page" in response.text
    assert 'data-testid="edit-task-form"' in response.text


@pytest.mark.api
def test_missing_task_detail_redirects_home(client):
    response = client.get("/tasks/99999", follow_redirects=False)

    assert response.status_code == 303
    assert "error" in response.headers["location"].lower()
