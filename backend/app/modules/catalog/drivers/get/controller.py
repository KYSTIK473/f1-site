from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter

from .handler import GetDriverHandler

router = APIRouter()


@router.get("/drivers/{item_id}")
@inject_sync
def get_drivers(
    item_id: int,
    handler: FromDishka[GetDriverHandler],
):
    return handler(item_id)
