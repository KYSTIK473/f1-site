from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter

from .handler import GetRuleHandler

router = APIRouter()


@router.get("/rules/{item_id}")
@inject_sync
def get_rules(
    item_id: int,
    handler: FromDishka[GetRuleHandler],
):
    return handler(item_id)
