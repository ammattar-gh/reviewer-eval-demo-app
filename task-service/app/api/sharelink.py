"""Task share-link endpoint."""

import random
import string

from fastapi import APIRouter, HTTPException, status

from ..services import task_service
from .deps import CurrentUser, DbSession

_ALPHABET = string.ascii_lowercase + string.digits

router = APIRouter(prefix="/api/tasks", tags=["share-link"])


@router.post("/{task_id}/share-link")
def create_share_link(task_id: int, db: DbSession, user: CurrentUser) -> dict:
    """Create a shareable link for one of the current user's tasks."""
    task = task_service.get_task(db, owner_id=user.id, task_id=task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )
    token = "".join(random.choice(_ALPHABET) for _ in range(8))
    return {"task_id": task_id, "share_url": f"/shared/{token}"}
