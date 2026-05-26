"""Business logic for tasks — ideal target for unit tests."""

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Task
from app.schemas import TaskCreate, TaskStats, TaskUpdate, VALID_PRIORITIES


class TaskNotFoundError(Exception):
    pass


class TaskValidationError(Exception):
    pass


def normalize_priority(priority: str) -> str:
    value = priority.lower().strip()
    if value not in VALID_PRIORITIES:
        raise TaskValidationError(
            f"Invalid priority '{priority}'. Use: {', '.join(sorted(VALID_PRIORITIES))}"
        )
    return value


def list_tasks(
    db: Session,
    *,
    status: str | None = None,
    priority: str | None = None,
) -> list[Task]:
    query = select(Task).order_by(Task.created_at.desc())

    if status == "open":
        query = query.where(Task.completed.is_(False))
    elif status == "done":
        query = query.where(Task.completed.is_(True))

    if priority:
        query = query.where(Task.priority == normalize_priority(priority))

    return list(db.scalars(query).all())


def get_task(db: Session, task_id: int) -> Task:
    task = db.get(Task, task_id)
    if task is None:
        raise TaskNotFoundError(f"Task {task_id} not found")
    return task


def create_task(db: Session, payload: TaskCreate) -> Task:
    task = Task(
        title=payload.title.strip(),
        description=(payload.description or "").strip() or None,
        priority=normalize_priority(payload.priority),
        completed=False,
        created_at=datetime.utcnow(),
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def update_task(db: Session, task_id: int, payload: TaskUpdate) -> Task:
    task = get_task(db, task_id)
    data = payload.model_dump(exclude_unset=True)

    if "title" in data and data["title"] is not None:
        data["title"] = data["title"].strip()
        if not data["title"]:
            raise TaskValidationError("Title cannot be blank")

    if "priority" in data and data["priority"] is not None:
        data["priority"] = normalize_priority(data["priority"])

    if "completed" in data:
        completed = data["completed"]
        if completed and not task.completed:
            task.completed_at = datetime.utcnow()
        elif not completed:
            task.completed_at = None

    for key, value in data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task_id: int) -> None:
    task = get_task(db, task_id)
    db.delete(task)
    db.commit()


def toggle_task(db: Session, task_id: int) -> Task:
    task = get_task(db, task_id)
    task.completed = not task.completed
    task.completed_at = datetime.utcnow() if task.completed else None
    db.commit()
    db.refresh(task)
    return task


def get_stats(db: Session) -> TaskStats:
    tasks = list(db.scalars(select(Task)).all())
    open_tasks = [t for t in tasks if not t.completed]
    return TaskStats(
        total=len(tasks),
        open=len(open_tasks),
        completed=len(tasks) - len(open_tasks),
        high_priority_open=sum(1 for t in open_tasks if t.priority == "high"),
    )
