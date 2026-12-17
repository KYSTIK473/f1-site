import secrets

from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import Depends, Header, HTTPException, Request

from .session_repository import AdminSessionRepository
from .tokens import COOKIE


@inject_sync
def current_admin(request: Request, repository: FromDishka[AdminSessionRepository]):
    return repository.find_admin(request.cookies.get(COOKIE, ""))


def require_admin(admin=Depends(current_admin)):
    if admin is None:
        raise HTTPException(401, "Требуется вход администратора")
    return admin


@inject_sync
def require_write(
    repository: FromDishka[AdminSessionRepository],
    admin=Depends(require_admin),
    csrf: str = Header("", alias="X-CSRF-Token"),
):
    if not secrets.compare_digest(csrf.encode(), admin["csrf_token"].encode()):
        raise HTTPException(403, "Недействительный CSRF-токен")
    repository.set_actor(admin["username"])
    return admin
