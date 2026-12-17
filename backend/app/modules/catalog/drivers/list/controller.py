from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from ...pagination import PageQuery
from .handler import ListDriversHandler

router = APIRouter()


@router.get("/drivers")
@inject_sync
def list_drivers(
    handler: FromDishka[ListDriversHandler],
    page: PageQuery = Depends(),
):
    return handler(page)
