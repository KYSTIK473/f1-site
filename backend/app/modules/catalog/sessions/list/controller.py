from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from ...pagination import PageQuery
from .handler import ListSessionsHandler

router = APIRouter()


@router.get("/sessions")
@inject_sync
def list_sessions(
    handler: FromDishka[ListSessionsHandler],
    page: PageQuery = Depends(),
):
    return handler(page)
