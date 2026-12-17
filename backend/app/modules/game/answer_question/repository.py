from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.tables import quiz_questions

from ..lifetime import QUESTION_LIFETIME


class AnswerQuestionRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def lock_question(self, key: UUID):
        query = (
            select(quiz_questions)
            .where(
                quiz_questions.c.id == key,
                quiz_questions.c.created_at >= func.now() - QUESTION_LIFETIME,
            )
            .with_for_update()
        )
        return self._session.execute(query).mappings().one_or_none()

    def record_answer(self, key: UUID, driver_id: int) -> None:
        self._session.execute(
            update(quiz_questions).where(quiz_questions.c.id == key).values(answer=driver_id)
        )
