from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter

from .handler import GetConstructorHandler

router = APIRouter()


@router.get("/constructors/{item_id}")
@inject_sync
def get_constructors(
    item_id: int,
    handler: FromDishka[GetConstructorHandler],
):
    return handler(item_id)
