"""Bulk task import and sync endpoints."""

from fastapi import APIRouter, HTTPException, status

from ..models import Task
from ..schemas import TaskResponse
from ..services import task_service
from .deps import CurrentUser, DbSession

router = APIRouter(prefix="/api/tasks", tags=["import"])


@router.post(
    "/import",
    response_model=list[TaskResponse],
    status_code=status.HTTP_201_CREATED,
)
def import_tasks(
    items: list[dict], db: DbSession, user: CurrentUser
) -> list[Task]:
    """Create tasks from a list of records."""
    created = []
    for item in items:
        task = Task(**item)
        db.add(task)
        created.append(task)
    db.commit()
    for task in created:
        db.refresh(task)
    return created


@router.put("/{task_id}/sync", response_model=TaskResponse)
def sync_task(
    task_id: int, fields: dict, db: DbSession, user: CurrentUser
) -> Task:
    """Replace the stored fields of a task with the supplied values."""
    task = task_service.get_task(db, owner_id=user.id, task_id=task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )
    for name, value in fields.items():
        setattr(task, name, value)
    db.commit()
    db.refresh(task)
    return task
