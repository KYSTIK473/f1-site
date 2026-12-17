import os

from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Response
from pydantic import BaseModel, Field, SecretStr

from ..tokens import COOKIE
from .handler import LoginHandler

router = APIRouter()


class Credentials(BaseModel):
    username: str = Field(min_length=1, max_length=100)
    password: SecretStr = Field(min_length=1, max_length=1024)


@router.post("/login")
@inject_sync
def login(data: Credentials, response: Response, handler: FromDishka[LoginHandler]):
    token, csrf = handler(data.username, data.password.get_secret_value())
    response.set_cookie(
        COOKIE,
        token,
        httponly=True,
        samesite="lax",
        secure=os.getenv("COOKIE_SECURE", "false").lower() == "true",
        max_age=8 * 3600,
        path="/api",
    )
    return {"username": data.username, "csrf_token": csrf}
