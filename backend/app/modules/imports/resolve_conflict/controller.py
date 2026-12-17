from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import require_write

from .dto import Resolution
from .handler import ResolveConflictHandler

router = APIRouter()


@router.post("/conflicts/{conflict_id}/resolve")
@inject_sync
def resolve_conflict(
    conflict_id: int,
    body: Resolution,
    handler: FromDishka[ResolveConflictHandler],
    admin=Depends(require_write),
):
    return handler(conflict_id, body.decision, admin["username"])
