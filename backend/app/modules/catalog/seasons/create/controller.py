from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import require_write

from .dto import SeasonsCreate
from .handler import CreateSeasonHandler

router = APIRouter()


@router.post("/admin/seasons", status_code=201)
@inject_sync
def create_seasons(
    data: SeasonsCreate,
    handler: FromDishka[CreateSeasonHandler],
    admin=Depends(require_write),
):
    return handler(data)
