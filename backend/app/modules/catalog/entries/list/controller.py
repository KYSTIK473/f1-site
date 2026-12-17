from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from ...pagination import PageQuery
from .handler import ListEntriesHandler

router = APIRouter()


@router.get("/entries")
@inject_sync
def list_entries(
    handler: FromDishka[ListEntriesHandler],
    page: PageQuery = Depends(),
):
    return handler(page)
