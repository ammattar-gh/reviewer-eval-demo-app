"""Task export endpoint."""

import json

from fastapi import APIRouter

from ..schemas import TaskResponse
from ..services import task_service
from .deps import CurrentUser, DbSession

router = APIRouter(prefix="/api/export", tags=["export"])


@router.post("")
async def export_tasks(db: DbSession, user: CurrentUser) -> dict:
    """Write the current user's tasks to a file and return the location."""
    tasks = task_service.list_tasks(db, owner_id=user.id)
    records = [TaskResponse.model_validate(t).model_dump(mode="json") for t in tasks]
    path = f"exports/tasks-{user.id}.json"
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(records, fh)
    return {"count": len(records), "path": path}
