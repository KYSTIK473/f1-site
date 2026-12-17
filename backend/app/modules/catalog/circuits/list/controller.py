from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from ...pagination import PageQuery
from .handler import ListCircuitsHandler

router = APIRouter()


@router.get("/circuits")
@inject_sync
def list_circuits(
    handler: FromDishka[ListCircuitsHandler],
    page: PageQuery = Depends(),
):
    return handler(page)
