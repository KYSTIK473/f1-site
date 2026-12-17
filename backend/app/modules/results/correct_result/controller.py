from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import require_write

from .dto import Correction
from .handler import CorrectResultHandler

router = APIRouter()


@router.patch("/admin/sessions/{sid}/results/{pid}")
@inject_sync
def correct(
    sid: int,
    pid: int,
    data: Correction,
    handler: FromDishka[CorrectResultHandler],
    admin=Depends(require_write),
):
    return handler(sid, pid, data, admin["username"])
