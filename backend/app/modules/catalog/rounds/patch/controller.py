from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import require_write

from .dto import RoundsPatch
from .handler import PatchRoundHandler

router = APIRouter()


@router.patch("/admin/rounds/{item_id}")
@inject_sync
def patch_rounds(
    item_id: int,
    data: RoundsPatch,
    handler: FromDishka[PatchRoundHandler],
    admin=Depends(require_write),
):
    return handler(item_id, data)
