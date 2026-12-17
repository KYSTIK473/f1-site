from typing import Literal

from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends, Query

from app.modules.auth.dependencies import require_admin

from .handler import ListConflictsHandler

router = APIRouter()


@router.get("/conflicts")
@inject_sync
def conflicts(
    handler: FromDishka[ListConflictsHandler],
    state: Literal["open", "kept", "accepted"] | None = None,
    limit: int = Query(30, ge=1, le=100),
    offset: int = Query(0, ge=0),
    admin=Depends(require_admin),
):
    return handler(state, limit, offset)
