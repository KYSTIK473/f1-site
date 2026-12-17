from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter

from .handler import CheckHealthHandler

router = APIRouter()


@router.get("/health")
@inject_sync
def health(handler: FromDishka[CheckHealthHandler]):
    return handler()
