from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Query

from .handler import GetReportHandler

router = APIRouter()


@router.get("/reports/{key}")
@inject_sync
def report(
    key: str,
    handler: FromDishka[GetReportHandler],
    season_id: int | None = None,
    limit: int = Query(200, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    return handler(key, season_id, limit, offset)
