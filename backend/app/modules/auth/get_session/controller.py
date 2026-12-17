from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Request

from ..tokens import COOKIE
from .handler import GetSessionHandler

router = APIRouter()


@router.get("/me")
@inject_sync
def whoami(request: Request, handler: FromDishka[GetSessionHandler]):
    return handler(request.cookies.get(COOKIE, ""))
