"""
Lesson 2 — Service tests with an in-memory database.

Target: create_task, get_task, list_tasks, toggle_task, delete_task, get_stats

The db_session fixture (tests/conftest.py) gives each test a fresh SQLite DB
in RAM — fast, isolated, no files left on disk.

Run:
    pytest tests/unit/test_task_service_db.py -v
"""

import pytest

from app.schemas import TaskCreate, TaskUpdate
from app.services import task_service


def _create(db, title: str, *, priority: str = "medium", description: str | None = None):
    """Small helper so tests stay focused on behavior, not boilerplate."""
    return task_service.create_task(
        db, TaskCreate(title=title, priority=priority, description=description)
    )


# --- create_task ---


@pytest.mark.unit
def test_create_task_persists_fields(db_session):
    task = _create(db_session, "Buy milk", priority="high", description="  2%  ")

    assert task.id is not None
    assert task.title == "Buy milk"
    assert task.priority == "high"
    assert task.description == "2%"  # stripped
    assert task.completed is False
    assert task.completed_at is None


@pytest.mark.unit
def test_list_tasks_normalizes_priority_filter(db_session):
    """list_tasks calls normalize_priority on the filter string (not Pydantic)."""
    high = _create(db_session, "Stretch", priority="high")
    _create(db_session, "Other", priority="low")

    results = task_service.list_tasks(db_session, priority="HIGH")
    assert len(results) == 1
    assert results[0].id == high.id


# --- get_task ---


@pytest.mark.unit
def test_get_task_returns_existing(db_session):
    created = _create(db_session, "Walk dog")
    fetched = task_service.get_task(db_session, created.id)
    assert fetched.title == "Walk dog"


@pytest.mark.unit
def test_get_task_raises_when_missing(db_session):
    with pytest.raises(task_service.TaskNotFoundError, match="999"):
        task_service.get_task(db_session, 999)


# --- list_tasks filters ---


@pytest.mark.unit
def test_list_tasks_filters_by_status(db_session):
    open_task = _create(db_session, "Open item")
    done_task = _create(db_session, "Done item")
    task_service.toggle_task(db_session, done_task.id)

    open_only = task_service.list_tasks(db_session, status="open")
    done_only = task_service.list_tasks(db_session, status="done")

    assert [t.id for t in open_only] == [open_task.id]
    assert [t.id for t in done_only] == [done_task.id]


@pytest.mark.unit
def test_list_tasks_filters_by_priority(db_session):
    _create(db_session, "Low", priority="low")
    high = _create(db_session, "High", priority="high")

    results = task_service.list_tasks(db_session, priority="high")
    assert len(results) == 1
    assert results[0].id == high.id


# --- toggle_task ---


@pytest.mark.unit
def test_toggle_task_marks_complete_and_sets_timestamp(db_session):
    task = _create(db_session, "Email team")
    assert task.completed is False

    toggled = task_service.toggle_task(db_session, task.id)
    assert toggled.completed is True
    assert toggled.completed_at is not None

    reopened = task_service.toggle_task(db_session, task.id)
    assert reopened.completed is False
    assert reopened.completed_at is None


# --- delete_task ---


@pytest.mark.unit
def test_delete_task_removes_record(db_session):
    task = _create(db_session, "Temporary")
    task_service.delete_task(db_session, task.id)

    with pytest.raises(task_service.TaskNotFoundError):
        task_service.get_task(db_session, task.id)


# --- get_stats ---


@pytest.mark.unit
def test_get_stats_counts_open_done_and_high_priority(db_session):
    _create(db_session, "A", priority="low")
    _create(db_session, "B", priority="high")
    urgent = _create(db_session, "C", priority="high")
    task_service.toggle_task(db_session, urgent.id)

    stats = task_service.get_stats(db_session)

    assert stats.total == 3
    assert stats.open == 2
    assert stats.completed == 1
    assert stats.high_priority_open == 1  # only "B" is high + open


# --- update_task validation ---


@pytest.mark.unit
def test_update_task_rejects_blank_title(db_session):
    task = _create(db_session, "Valid title")

    with pytest.raises(task_service.TaskValidationError, match="blank"):
        task_service.update_task(
            db_session, task.id, TaskUpdate(title="   ")
        )


@pytest.mark.unit
def test_update_task_can_mark_complete(db_session):
    task = _create(db_session, "Ship feature")

    updated = task_service.update_task(
        db_session, task.id, TaskUpdate(completed=True)
    )

    assert updated.completed is True
    assert updated.completed_at is not None


@pytest.mark.unit
def test_update_task_can_change_priority(db_session):
    task = _create(db_session, "Reprioritize", priority="low")

    updated = task_service.update_task(
        db_session, task.id, TaskUpdate(priority="high")
    )

    assert updated.priority == "high"


@pytest.mark.unit
def test_update_task_reopen_clears_completed_at(db_session):
    task = _create(db_session, "Reopen me")
    task_service.update_task(db_session, task.id, TaskUpdate(completed=True))

    reopened = task_service.update_task(
        db_session, task.id, TaskUpdate(completed=False)
    )

    assert reopened.completed is False
    assert reopened.completed_at is None
