from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import require_write

from .handler import PublishSessionHandler

router = APIRouter()


@router.post("/admin/sessions/{sid}/publish")
@inject_sync
def publish(
    sid: int,
    handler: FromDishka[PublishSessionHandler],
    admin=Depends(require_write),
):
    return handler(sid, admin["username"])
