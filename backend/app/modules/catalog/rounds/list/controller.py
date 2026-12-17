from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from ...pagination import PageQuery
from .handler import ListRoundsHandler

router = APIRouter()


@router.get("/rounds")
@inject_sync
def list_rounds(
    handler: FromDishka[ListRoundsHandler],
    page: PageQuery = Depends(),
):
    return handler(page)
