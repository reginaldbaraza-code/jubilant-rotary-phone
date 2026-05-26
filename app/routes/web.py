from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.config import BASE_DIR
from app.database import get_db
from app.schemas import TaskCreate, TaskUpdate
from app.services import task_service

router = APIRouter(tags=["web"])
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@router.get("/", response_class=HTMLResponse)
def home(
    request: Request,
    status: str | None = None,
    priority: str | None = None,
    db: Session = Depends(get_db),
):
    tasks = task_service.list_tasks(db, status=status, priority=priority)
    stats = task_service.get_stats(db)
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "tasks": tasks,
            "stats": stats,
            "filter_status": status or "",
            "filter_priority": priority or "",
            "error": request.query_params.get("error"),
            "success": request.query_params.get("success"),
        },
    )


@router.get("/tasks/{task_id}", response_class=HTMLResponse)
def task_detail(request: Request, task_id: int, db: Session = Depends(get_db)):
    try:
        task = task_service.get_task(db, task_id)
    except task_service.TaskNotFoundError:
        return RedirectResponse(url="/?error=Task+not+found", status_code=303)
    return templates.TemplateResponse(
        request, "detail.html", {"task": task, "error": None}
    )


@router.post("/tasks")
def create_task_web(
    title: str = Form(...),
    description: str = Form(default=""),
    priority: str = Form(default="medium"),
    db: Session = Depends(get_db),
):
    try:
        task_service.create_task(
            db,
            TaskCreate(title=title, description=description or None, priority=priority),  # type: ignore[arg-type]
        )
        return RedirectResponse(url="/?success=Task+created", status_code=303)
    except Exception as exc:
        return RedirectResponse(
            url=f"/?error={str(exc).replace(' ', '+')}", status_code=303
        )


@router.post("/tasks/{task_id}/toggle")
def toggle_task_web(task_id: int, db: Session = Depends(get_db)):
    try:
        task_service.toggle_task(db, task_id)
        return RedirectResponse(url="/?success=Task+updated", status_code=303)
    except task_service.TaskNotFoundError:
        return RedirectResponse(url="/?error=Task+not+found", status_code=303)


@router.post("/tasks/{task_id}/delete")
def delete_task_web(task_id: int, db: Session = Depends(get_db)):
    try:
        task_service.delete_task(db, task_id)
        return RedirectResponse(url="/?success=Task+deleted", status_code=303)
    except task_service.TaskNotFoundError:
        return RedirectResponse(url="/?error=Task+not+found", status_code=303)


@router.post("/tasks/{task_id}/edit")
def edit_task_web(
    task_id: int,
    title: str = Form(...),
    description: str = Form(default=""),
    priority: str = Form(default="medium"),
    db: Session = Depends(get_db),
):
    try:
        task_service.update_task(
            db,
            task_id,
            TaskUpdate(
                title=title,
                description=description or None,
                priority=priority,  # type: ignore[arg-type]
            ),
        )
        return RedirectResponse(
            url=f"/tasks/{task_id}?success=Saved", status_code=303
        )
    except task_service.TaskNotFoundError:
        return RedirectResponse(url="/?error=Task+not+found", status_code=303)
    except Exception as exc:
        return RedirectResponse(
            url=f"/tasks/{task_id}?error={str(exc).replace(' ', '+')}",
            status_code=303,
        )
