from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import require_write

from .dto import SessionsPatch
from .handler import PatchSessionHandler

router = APIRouter()


@router.patch("/admin/sessions/{item_id}")
@inject_sync
def patch_sessions(
    item_id: int,
    data: SessionsPatch,
    handler: FromDishka[PatchSessionHandler],
    admin=Depends(require_write),
):
    return handler(item_id, data, admin["username"])
