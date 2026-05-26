# Task Board — Learn Automated Testing

A small but **fully functional** task manager built for hands-on lessons in Python testing: unit tests, API tests, coverage reports, and Playwright end-to-end tests.

## What you get

| Layer | Purpose |
|--------|---------|
| **Web UI** (`/`) | Create, filter, complete, edit, and delete tasks |
| **REST API** (`/api/tasks`, `/docs`) | JSON endpoints for API/integration tests |
| **Service layer** (`app/services/task_service.py`) | Pure business logic — best place for **unit tests** |
| **`data-testid` attributes** | Stable selectors for **Playwright** later |

Demo tasks are seeded on first run so the UI is never empty.

## Quick start

```bash
cd jubilant-rotary-phone
python3.11 -m venv .venv    # Python 3.11–3.13 recommended (3.14 not yet supported by all deps)
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Run the app
uvicorn app.main:app --reload
```

Open **http://127.0.0.1:8000** in your browser.

### Run the smoke tests (optional preview)

```bash
pytest
```

## Project layout

```
app/
  main.py              # FastAPI app + startup
  models.py            # SQLAlchemy Task model
  schemas.py           # Pydantic validation
  services/
    task_service.py    # ← unit test target
  routes/
    api.py             # JSON API
    web.py             # HTML pages
templates/             # Jinja2 HTML
static/                # CSS + JS
tests/
  conftest.py          # test DB + TestClient fixtures
  test_smoke.py        # minimal API smoke tests
```

## Learning path (step by step)

We'll work through these together in follow-up sessions:

1. **Unit tests** — test `normalize_priority`, `get_stats`, validation errors (no database, no HTTP).
2. **Service + DB tests** — use the `db_session` fixture to test create/update/toggle.
3. **API tests** — expand `tests/test_smoke.py` style tests with `httpx`/`TestClient`.
4. **Coverage reports** — `pytest --cov=app --cov-report=html`.
5. **Playwright E2E** — browser tests clicking `[data-testid=...]` on the real UI.
6. **Test reports** — HTML/JUnit output for CI.

## API cheat sheet

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/tasks` | List tasks (`?status=open&priority=high`) |
| GET | `/api/tasks/stats` | Counts |
| POST | `/api/tasks` | Create (`{"title":"...", "priority":"medium"}`) |
| PATCH | `/api/tasks/{id}` | Update fields |
| POST | `/api/tasks/{id}/toggle` | Flip completed |
| DELETE | `/api/tasks/{id}` | Remove |

Interactive docs: **http://127.0.0.1:8000/docs**

## Playwright (later)

Dependencies are already in `requirements.txt`. When we reach that lesson:

```bash
playwright install
pytest tests/e2e --headed   # we'll add this folder together
```

---

**Next step:** Say when you're ready for **Lesson 1 — your first unit tests** on `task_service.py`.
