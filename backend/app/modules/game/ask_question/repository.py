import random
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import and_, delete, func, insert, select
from sqlalchemy.orm import Session

from app.tables import quiz_questions, v_driver_history

from ..lifetime import QUESTION_LIFETIME


@dataclass(frozen=True)
class PublishedFact:
    correct_id: int
    correct_name: str
    year: int
    round_name: str
    prompt: str
    options: list[dict]


history = v_driver_history.c
FACTS = (
    (and_(history.kind == "race", history.position == 1), "Кто выиграл гонку"),
    (and_(history.kind == "qualifying", history.position == 1), "Кто выиграл квалификацию"),
    (
        and_(history.kind == "race", history.fastest_lap.is_(True)),
        "Кто показал быстрый круг в гонке",
    ),
    (and_(history.kind == "race", history.grid == 1), "Кто стартовал с первой позиции в гонке"),
    (and_(history.kind == "sprint", history.position == 1), "Кто выиграл спринт"),
)


class AskQuestionRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def draw_fact(self) -> PublishedFact | None:
        for predicate, prompt in random.sample(FACTS, len(FACTS)):
            # A fact must identify exactly one answer in a session with other participants.
            candidate = (
                select(
                    history.session_id,
                    func.min(history.driver_id).filter(predicate).label("correct_id"),
                    history.year,
                    history.round_name,
                )
                .group_by(history.session_id, history.year, history.round_name)
                .having(func.count().filter(predicate) == 1, func.count() >= 2)
                .order_by(func.random())
                .limit(1)
                .cte("candidate")
            )
            # The answer and all options come from the same snapshot, including during corrections.
            query = (
                select(
                    candidate.c.correct_id,
                    candidate.c.year,
                    candidate.c.round_name,
                    history.driver_id,
                    history.driver_name,
                )
                .select_from(
                    candidate.join(v_driver_history, history.session_id == candidate.c.session_id)
                )
                .order_by((history.driver_id == candidate.c.correct_id).desc(), func.random())
                .limit(4)
            )
            rows = self._session.execute(query).all()
            if rows:
                answer = rows[0]
                return PublishedFact(
                    correct_id=answer.correct_id,
                    correct_name=answer.driver_name,
                    year=answer.year,
                    round_name=answer.round_name,
                    prompt=prompt,
                    options=[{"id": row.driver_id, "name": row.driver_name} for row in rows],
                )
        return None

    def save(
        self, key: UUID, question: str, options: list[dict], correct_id: int, explanation: str
    ) -> None:
        self._session.execute(
            delete(quiz_questions).where(
                quiz_questions.c.created_at < func.now() - QUESTION_LIFETIME
            )
        )
        self._session.execute(
            insert(quiz_questions).values(
                id=key,
                question=question,
                options=options,
                correct_driver_id=correct_id,
                explanation=explanation,
            )
        )
