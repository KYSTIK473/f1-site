from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import require_write

from .handler import RemoveResultHandler

router = APIRouter()


@router.delete("/admin/sessions/{sid}/results/{pid}", status_code=204)
@inject_sync
def remove(
    sid: int,
    pid: int,
    handler: FromDishka[RemoveResultHandler],
    admin=Depends(require_write),
):
    return handler(sid, pid, admin["username"])
