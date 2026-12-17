from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import require_write

from .dto import DriversPatch
from .handler import PatchDriverHandler

router = APIRouter()


@router.patch("/admin/drivers/{item_id}")
@inject_sync
def patch_drivers(
    item_id: int,
    data: DriversPatch,
    handler: FromDishka[PatchDriverHandler],
    admin=Depends(require_write),
):
    return handler(item_id, data)
