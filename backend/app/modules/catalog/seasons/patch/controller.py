from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import require_write

from .dto import SeasonsPatch
from .handler import PatchSeasonHandler

router = APIRouter()


@router.patch("/admin/seasons/{item_id}")
@inject_sync
def patch_seasons(
    item_id: int,
    data: SeasonsPatch,
    handler: FromDishka[PatchSeasonHandler],
    admin=Depends(require_write),
):
    return handler(item_id, data)
