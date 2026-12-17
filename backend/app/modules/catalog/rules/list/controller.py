from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from ...pagination import PageQuery
from .handler import ListRulesHandler

router = APIRouter()


@router.get("/rules")
@inject_sync
def list_rules(
    handler: FromDishka[ListRulesHandler],
    page: PageQuery = Depends(),
):
    return handler(page)
