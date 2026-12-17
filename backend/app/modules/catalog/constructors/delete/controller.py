from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends, Response

from app.modules.auth.dependencies import require_write

from .handler import DeleteConstructorHandler

router = APIRouter()


@router.delete("/admin/constructors/{item_id}", status_code=204)
@inject_sync
def delete_constructors(
    item_id: int,
    handler: FromDishka[DeleteConstructorHandler],
    admin=Depends(require_write),
):
    handler(item_id)
    return Response(status_code=204)
