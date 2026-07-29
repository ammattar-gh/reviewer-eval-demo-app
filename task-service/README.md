# Task Service

A small, self-contained **task-management REST API** built with FastAPI and
SQLAlchemy. Users can register, authenticate, and manage a personal list of
tasks (create, list, update status, delete). It is intended as a clean,
realistic backend service that is easy to read end-to-end.

## What it does

The service models a single domain: **tasks owned by users**.

| Resource | Endpoint | Description |
|----------|----------|-------------|
| Auth | `POST /api/auth/register` | Create a user account |
| Auth | `POST /api/auth/login` | Obtain a JWT access token |
| Tasks | `GET /api/tasks` | List the current user's tasks |
| Tasks | `POST /api/tasks` | Create a task |
| Tasks | `GET /api/tasks/{id}` | Fetch one task |
| Tasks | `PATCH /api/tasks/{id}` | Update a task (title/description/status) |
| Tasks | `DELETE /api/tasks/{id}` | Delete a task |

## Architecture

```
app/
├── main.py            # FastAPI application + router wiring
├── config.py          # Settings (pydantic-settings)
├── database.py        # SQLAlchemy engine/session, Base
├── models.py          # ORM models: User, Task
├── schemas.py         # Pydantic request/response models
├── core/
│   └── security.py     # Password hashing + JWT helpers
├── api/
│   ├── deps.py         # Shared dependencies (DB session, current user)
│   ├── auth.py         # Registration + login
│   └── tasks.py        # Task CRUD (scoped to the authenticated user)
└── services/
    └── task_service.py # Task business logic (DB access)
```

The layering is deliberate: `api/` handles HTTP, `services/` holds business
logic and data access, `models/` and `schemas/` define persistence and wire
formats respectively. Queries are parameterized through the ORM, passwords are
hashed with bcrypt, and every task operation is scoped to the authenticated
owner.

## Running locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
# Interactive docs at http://localhost:8000/docs
```

## Tests

```bash
pytest
```
