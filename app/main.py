from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import BASE_DIR, settings
from app.database import init_db
from app.routes import api, web
from app.services import task_service
from app.database import SessionLocal


def seed_demo_tasks() -> None:
    db = SessionLocal()
    try:
        if task_service.list_tasks(db):
            return
        from app.schemas import TaskCreate

        demos = [
            TaskCreate(
                title="Learn pytest basics",
                description="Write your first unit test for normalize_priority.",
                priority="high",
            ),
            TaskCreate(
                title="Explore the REST API",
                description="Open /docs and try GET /api/tasks.",
                priority="medium",
            ),
            TaskCreate(
                title="Prepare for Playwright",
                description="Notice data-testid attributes in the HTML.",
                priority="low",
            ),
        ]
        for item in demos:
            task_service.create_task(db, item)
    finally:
        db.close()


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    seed_demo_tasks()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.include_router(web.router)
app.include_router(api.router)

static_dir = BASE_DIR / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.app_name}
