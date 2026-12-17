from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter

from .handler import GetRoundHandler

router = APIRouter()


@router.get("/rounds/{item_id}")
@inject_sync
def get_rounds(
    item_id: int,
    handler: FromDishka[GetRoundHandler],
):
    return handler(item_id)
