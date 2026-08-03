"""Task intake endpoint with per-user limits."""

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import func, select

from ..models import Task
from ..schemas import TaskCreate, TaskResponse
from ..services import task_service
from .deps import CurrentUser, DbSession

MAX_OPEN_TASKS = 50

router = APIRouter(prefix="/api/intake", tags=["intake"])


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def intake_task(payload: TaskCreate, db: DbSession, user: CurrentUser) -> Task:
    """Create a task for the current user, subject to per-user limits."""
    open_count = db.scalar(
        select(func.count()).select_from(Task).where(Task.owner_id == user.id)
    )
    if open_count >= MAX_OPEN_TASKS:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Task limit reached"
        )

    existing = db.scalar(
        select(Task).where(Task.owner_id == user.id, Task.title == payload.title)
    )
    if existing is not None:
        return existing

    return task_service.create_task(db, owner_id=user.id, payload=payload)
