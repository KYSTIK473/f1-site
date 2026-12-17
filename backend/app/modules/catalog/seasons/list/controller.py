from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from ...pagination import PageQuery
from .handler import ListSeasonsHandler

router = APIRouter()


@router.get("/seasons")
@inject_sync
def list_seasons(
    handler: FromDishka[ListSeasonsHandler],
    page: PageQuery = Depends(),
):
    return handler(page)
