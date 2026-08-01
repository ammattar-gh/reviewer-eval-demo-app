"""Task CRUD endpoints, scoped to the authenticated user."""

from fastapi import APIRouter, HTTPException, status

from ..models import Task, TaskStatus
from ..schemas import TaskCreate, TaskResponse, TaskUpdate
from ..services import task_service
from .deps import CurrentUser, DbSession

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


def _get_owned_task_or_404(db, owner_id: int, task_id: int) -> Task:
    """Fetch a task owned by the user or raise 404."""
    task = task_service.get_task(db, owner_id=owner_id, task_id=task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )
    return task


@router.get("", response_model=list[TaskResponse])
def list_tasks(
    db: DbSession,
    user: CurrentUser,
    status: TaskStatus | None = None,
) -> list[Task]:
    """List the current user's tasks, optionally filtered by status."""
    return task_service.list_tasks(db, owner_id=user.id, status=status)


@router.get("/summary")
def task_summary(db: DbSession, user: CurrentUser) -> dict[str, int]:
    """Return a count of the current user's tasks grouped by status."""
    return task_service.count_by_status(db, owner_id=user.id)


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate, db: DbSession, user: CurrentUser) -> Task:
    """Create a task owned by the current user."""
    return task_service.create_task(db, owner_id=user.id, payload=payload)


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, db: DbSession, user: CurrentUser) -> Task:
    """Fetch one of the current user's tasks."""
    return _get_owned_task_or_404(db, user.id, task_id)


@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int, payload: TaskUpdate, db: DbSession, user: CurrentUser
) -> Task:
    """Update one of the current user's tasks."""
    task = _get_owned_task_or_404(db, user.id, task_id)
    return task_service.update_task(db, task=task, payload=payload)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: DbSession, user: CurrentUser) -> None:
    """Delete one of the current user's tasks."""
    task = _get_owned_task_or_404(db, user.id, task_id)
    task_service.delete_task(db, task=task)
