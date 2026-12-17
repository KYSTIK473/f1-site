from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import require_write

from .handler import RefreshCareersHandler

router = APIRouter()


@router.post("/admin/reports/refresh")
@inject_sync
def refresh(handler: FromDishka[RefreshCareersHandler], admin=Depends(require_write)):
    return handler()
