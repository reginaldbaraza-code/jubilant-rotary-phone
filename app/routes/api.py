from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import TaskCreate, TaskRead, TaskStats, TaskUpdate
from app.services import task_service

router = APIRouter(prefix="/api", tags=["api"])


@router.get("/tasks", response_model=list[TaskRead])
def api_list_tasks(
    status: str | None = None,
    priority: str | None = None,
    db: Session = Depends(get_db),
) -> list:
    try:
        return task_service.list_tasks(db, status=status, priority=priority)
    except task_service.TaskValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/tasks/stats", response_model=TaskStats)
def api_task_stats(db: Session = Depends(get_db)) -> TaskStats:
    return task_service.get_stats(db)


@router.get("/tasks/{task_id}", response_model=TaskRead)
def api_get_task(task_id: int, db: Session = Depends(get_db)) -> TaskRead:
    try:
        return task_service.get_task(db, task_id)
    except task_service.TaskNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/tasks", response_model=TaskRead, status_code=201)
def api_create_task(payload: TaskCreate, db: Session = Depends(get_db)) -> TaskRead:
    try:
        return task_service.create_task(db, payload)
    except task_service.TaskValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.patch("/tasks/{task_id}", response_model=TaskRead)
def api_update_task(
    task_id: int, payload: TaskUpdate, db: Session = Depends(get_db)
) -> TaskRead:
    try:
        return task_service.update_task(db, task_id, payload)
    except task_service.TaskNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except task_service.TaskValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/tasks/{task_id}/toggle", response_model=TaskRead)
def api_toggle_task(task_id: int, db: Session = Depends(get_db)) -> TaskRead:
    try:
        return task_service.toggle_task(db, task_id)
    except task_service.TaskNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.delete("/tasks/{task_id}", status_code=204)
def api_delete_task(task_id: int, db: Session = Depends(get_db)) -> None:
    try:
        task_service.delete_task(db, task_id)
    except task_service.TaskNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
