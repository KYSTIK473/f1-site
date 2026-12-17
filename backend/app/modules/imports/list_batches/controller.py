from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends, Query

from app.modules.auth.dependencies import require_admin

from .handler import ListBatchesHandler

router = APIRouter()


@router.get("/batches")
@inject_sync
def batches(
    handler: FromDishka[ListBatchesHandler],
    limit: int = Query(30, ge=1, le=100),
    offset: int = Query(0, ge=0),
    admin=Depends(require_admin),
):
    return handler(limit, offset)
