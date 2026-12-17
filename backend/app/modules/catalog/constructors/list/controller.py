from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from ...pagination import PageQuery
from .handler import ListConstructorsHandler

router = APIRouter()


@router.get("/constructors")
@inject_sync
def list_constructors(
    handler: FromDishka[ListConstructorsHandler],
    page: PageQuery = Depends(),
):
    return handler(page)
