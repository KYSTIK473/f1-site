from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter

from .handler import AskQuestionHandler

router = APIRouter()


@router.post("/questions", status_code=201)
@inject_sync
def question(handler: FromDishka[AskQuestionHandler]):
    return handler()
