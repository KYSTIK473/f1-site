from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import require_write

from .dto import CircuitsPatch
from .handler import PatchCircuitHandler

router = APIRouter()


@router.patch("/admin/circuits/{item_id}")
@inject_sync
def patch_circuits(
    item_id: int,
    data: CircuitsPatch,
    handler: FromDishka[PatchCircuitHandler],
    admin=Depends(require_write),
):
    return handler(item_id, data)
