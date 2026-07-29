"""Task business logic and data access.

All operations are scoped to an owner so a user can only ever see or mutate
their own tasks.
"""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..models import Task, TaskStatus
from ..schemas import TaskCreate, TaskUpdate


def list_tasks(
    db: Session, owner_id: int, status: TaskStatus | None = None
) -> list[Task]:
    """Return tasks belonging to the owner, newest first.

    If ``status`` is provided, only tasks in that status are returned.
    """
    stmt = select(Task).where(Task.owner_id == owner_id)
    if status is not None:
        stmt = stmt.where(Task.status == status)
    stmt = stmt.order_by(Task.created_at.desc())
    return list(db.scalars(stmt).all())


def count_by_status(db: Session, owner_id: int) -> dict[str, int]:
    """Return a count of the owner's tasks grouped by status.

    Every known status is present in the result, defaulting to zero, so
    callers get a stable shape regardless of which statuses exist.
    """
    counts = {status.value: 0 for status in TaskStatus}
    rows = db.execute(
        select(Task.status, func.count())
        .where(Task.owner_id == owner_id)
        .group_by(Task.status)
    ).all()
    for status, total in rows:
        counts[status.value] = total
    return counts


def get_task(db: Session, owner_id: int, task_id: int) -> Task | None:
    """Return a single task owned by the owner, or None."""
    stmt = select(Task).where(Task.id == task_id, Task.owner_id == owner_id)
    return db.scalars(stmt).first()


def create_task(db: Session, owner_id: int, payload: TaskCreate) -> Task:
    """Create and persist a new task for the owner."""
    task = Task(
        owner_id=owner_id,
        title=payload.title,
        description=payload.description,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def update_task(
    db: Session, task: Task, payload: TaskUpdate
) -> Task:
    """Apply a partial update to an existing task and persist it."""
    changes = payload.model_dump(exclude_unset=True)
    for field, value in changes.items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: Task) -> None:
    """Delete a task."""
    db.delete(task)
    db.commit()
