from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import require_write

from .dto import RoundsCreate
from .handler import CreateRoundHandler

router = APIRouter()


@router.post("/admin/rounds", status_code=201)
@inject_sync
def create_rounds(
    data: RoundsCreate,
    handler: FromDishka[CreateRoundHandler],
    admin=Depends(require_write),
):
    return handler(data)
