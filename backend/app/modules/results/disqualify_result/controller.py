from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import require_write

from .handler import DisqualifyResultHandler

router = APIRouter()


@router.post("/admin/sessions/{sid}/results/{pid}/disqualify")
@inject_sync
def disqualify(
    sid: int,
    pid: int,
    handler: FromDishka[DisqualifyResultHandler],
    admin=Depends(require_write),
):
    return handler(sid, pid, admin["username"])
