from fastapi import APIRouter

from .answer_question.controller import router as answer_question
from .ask_question.controller import router as ask_question

router = APIRouter(prefix="/game", tags=["Grill the Grid"])
router.include_router(ask_question)
router.include_router(answer_question)
