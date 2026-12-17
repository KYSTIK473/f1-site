from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter

from .handler import GetSessionHandler

router = APIRouter()


@router.get("/sessions/{item_id}")
@inject_sync
def get_sessions(
    item_id: int,
    handler: FromDishka[GetSessionHandler],
):
    return handler(item_id)
