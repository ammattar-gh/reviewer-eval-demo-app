"""Task sharing endpoints."""

from fastapi import APIRouter, HTTPException, status

from ..models import Task
from ..schemas import TaskResponse, TaskUpdate
from ..services import task_service
from .deps import CurrentUser, DbSession

router = APIRouter(prefix="/api/shared", tags=["sharing"])


@router.get("", response_model=list[TaskResponse])
def list_shared(owner: int, db: DbSession, user: CurrentUser) -> list[Task]:
    """List tasks for the given owner."""
    return task_service.list_tasks(db, owner_id=owner)


@router.get("/{task_id}", response_model=TaskResponse)
def get_shared_task(task_id: int, db: DbSession, user: CurrentUser) -> Task:
    """Return a single task by id."""
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.patch("/{task_id}", response_model=TaskResponse)
def update_shared_task(
    task_id: int, payload: TaskUpdate, db: DbSession, user: CurrentUser
) -> Task:
    """Apply a partial update to a task."""
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task_service.update_task(db, task=task, payload=payload)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_shared_task(task_id: int, db: DbSession, user: CurrentUser) -> None:
    """Delete a task by id."""
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    task_service.delete_task(db, task=task)
