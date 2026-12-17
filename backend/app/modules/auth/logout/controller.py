from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends, Request, Response

from ..dependencies import require_write
from ..tokens import COOKIE
from .handler import LogoutHandler

router = APIRouter()


@router.post("/logout", status_code=204)
@inject_sync
def logout(
    request: Request,
    response: Response,
    handler: FromDishka[LogoutHandler],
    admin=Depends(require_write),
):
    handler(request.cookies[COOKIE])
    response.delete_cookie(COOKIE, path="/api")
