from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import require_write

from .dto import SessionsCreate
from .handler import CreateSessionHandler

router = APIRouter()


@router.post("/admin/sessions", status_code=201)
@inject_sync
def create_sessions(
    data: SessionsCreate,
    handler: FromDishka[CreateSessionHandler],
    admin=Depends(require_write),
):
    return handler(data)
