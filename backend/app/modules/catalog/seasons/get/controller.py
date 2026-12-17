from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter

from .handler import GetSeasonHandler

router = APIRouter()


@router.get("/seasons/{item_id}")
@inject_sync
def get_seasons(
    item_id: int,
    handler: FromDishka[GetSeasonHandler],
):
    return handler(item_id)
