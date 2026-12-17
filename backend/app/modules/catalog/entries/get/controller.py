from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter

from .handler import GetEntryHandler

router = APIRouter()


@router.get("/entries/{item_id}")
@inject_sync
def get_entries(
    item_id: int,
    handler: FromDishka[GetEntryHandler],
):
    return handler(item_id)
