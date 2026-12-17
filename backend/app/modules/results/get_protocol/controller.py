from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import current_admin

from .handler import GetProtocolHandler

router = APIRouter()


@router.get("/sessions/{sid}/protocol")
@inject_sync
def protocol(sid: int, handler: FromDishka[GetProtocolHandler], admin=Depends(current_admin)):
    return handler(sid, is_admin=admin is not None)
