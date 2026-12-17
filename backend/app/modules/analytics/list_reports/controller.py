from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter

from .handler import ListReportsHandler

router = APIRouter()


@router.get("/reports")
@inject_sync
def reports(handler: FromDishka[ListReportsHandler]):
    return handler()
