from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter

from .handler import GetCircuitHandler

router = APIRouter()


@router.get("/circuits/{item_id}")
@inject_sync
def get_circuits(
    item_id: int,
    handler: FromDishka[GetCircuitHandler],
):
    return handler(item_id)
