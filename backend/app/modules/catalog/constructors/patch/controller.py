from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import require_write

from .dto import ConstructorsPatch
from .handler import PatchConstructorHandler

router = APIRouter()


@router.patch("/admin/constructors/{item_id}")
@inject_sync
def patch_constructors(
    item_id: int,
    data: ConstructorsPatch,
    handler: FromDishka[PatchConstructorHandler],
    admin=Depends(require_write),
):
    return handler(item_id, data)
