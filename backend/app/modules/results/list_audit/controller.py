from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends, Query

from app.modules.auth.dependencies import require_admin

from .handler import ListAuditHandler

router = APIRouter()


@router.get("/admin/audit")
@inject_sync
def audit(
    handler: FromDishka[ListAuditHandler],
    limit: int = Query(50, ge=1, le=200),
    admin=Depends(require_admin),
):
    return handler(limit)
