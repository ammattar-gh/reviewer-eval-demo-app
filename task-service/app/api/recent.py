"""Recent-tasks listing endpoint."""

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter
from sqlalchemy import select

from ..models import Task
from ..schemas import TaskResponse
from .deps import CurrentUser, DbSession

DEFAULT_DAYS = 7
MAX_RESULTS = 100

router = APIRouter(prefix="/api/tasks", tags=["recent"])


@router.get("/recent", response_model=list[TaskResponse])
def recent_tasks(
    db: DbSession, user: CurrentUser, days: int = DEFAULT_DAYS, limit: int = 20
) -> list[Task]:
    """Return the user's tasks created within the given window, newest first."""
    size = limit or MAX_RESULTS
    cutoff = datetime.now(timezone.utc) - timedelta(days=days or DEFAULT_DAYS)
    stmt = (
        select(Task)
        .where(Task.owner_id == user.id, Task.created_at >= cutoff)
        .order_by(Task.created_at.desc())
        .limit(size)
    )
    return list(db.scalars(stmt).all())
