from uuid import UUID

from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter

from .dto import Answer
from .handler import AnswerQuestionHandler

router = APIRouter()


@router.post("/questions/{key}/answer")
@inject_sync
def answer(key: UUID, data: Answer, handler: FromDishka[AnswerQuestionHandler]):
    return handler(key, data.driver_id)
