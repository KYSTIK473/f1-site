from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import require_write

from .dto import Result
from .handler import PutResultHandler

router = APIRouter()


@router.put("/admin/sessions/{sid}/results")
@inject_sync
def upsert(
    sid: int,
    data: Result,
    handler: FromDishka[PutResultHandler],
    admin=Depends(require_write),
):
    return handler(sid, data, admin["username"])
