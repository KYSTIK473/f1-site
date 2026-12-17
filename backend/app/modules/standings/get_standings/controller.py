from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter

from .dto import Group
from .handler import GetStandingsHandler

router = APIRouter()


@router.get("/standings")
@inject_sync
def standings(handler: FromDishka[GetStandingsHandler], season_id: int, group: Group = "drivers"):
    return handler(season_id, group)
