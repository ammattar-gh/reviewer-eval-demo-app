"""Batch task-status lookup endpoint."""

from fastapi import APIRouter
from sqlalchemy import select

from ..models import Task
from .deps import CurrentUser, DbSession

router = APIRouter(prefix="/api/tasks", tags=["batch"])


@router.post("/status")
def batch_status(
    task_ids: list[int], db: DbSession, user: CurrentUser
) -> dict[int, str]:
    """Return a mapping of task id to its current status for the given ids."""
    tasks = db.scalars(
        select(Task).where(Task.id.in_(task_ids), Task.owner_id == user.id)
    ).all()
    return {tid: task.status.value for tid, task in zip(task_ids, tasks)}
