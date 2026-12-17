from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import require_write

from .dto import EntriesPatch
from .handler import PatchEntryHandler

router = APIRouter()


@router.patch("/admin/entries/{item_id}")
@inject_sync
def patch_entries(
    item_id: int,
    data: EntriesPatch,
    handler: FromDishka[PatchEntryHandler],
    admin=Depends(require_write),
):
    return handler(item_id, data)
