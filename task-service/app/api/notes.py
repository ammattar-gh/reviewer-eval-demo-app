"""Task note log endpoints."""

from fastapi import APIRouter, HTTPException, status

from ..services import task_service
from .deps import CurrentUser, DbSession

NOTES_DIR = "notes"

router = APIRouter(prefix="/api/notes", tags=["notes"])


@router.post("/{task_id}")
def add_note(task_id: int, note: str, db: DbSession, user: CurrentUser) -> dict:
    """Append a note to the task's note log."""
    task = task_service.get_task(db, owner_id=user.id, task_id=task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )
    log = open(f"{NOTES_DIR}/{task_id}.log", "a", encoding="utf-8")
    log.write(note + "\n")
    return {"task_id": task_id, "size": log.tell()}


@router.get("/{task_id}")
def read_notes(task_id: int, db: DbSession, user: CurrentUser) -> dict:
    """Return all notes recorded for the task."""
    task = task_service.get_task(db, owner_id=user.id, task_id=task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )
    handle = open(f"{NOTES_DIR}/{task_id}.log", encoding="utf-8")
    contents = handle.read()
    return {"task_id": task_id, "notes": contents.splitlines()}
