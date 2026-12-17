import random
from uuid import uuid4

from app.errors import Conflict

from .repository import AskQuestionRepository


class AskQuestionHandler:
    def __init__(self, repository: AskQuestionRepository) -> None:
        self._repository = repository

    def __call__(self) -> dict:
        fact = self._repository.draw_fact()
        if fact is None:
            raise Conflict(
                "Для вопроса нужны опубликованная сессия с известным фактом и минимум два пилота",
            )
        options = random.sample(fact.options, len(fact.options))
        event = f"{fact.round_name} ({fact.year})"
        question = f"{fact.prompt} на этапе {event}?"
        explanation = f"{event}. {fact.prompt.replace('Кто', fact.correct_name, 1)}."
        key = uuid4()
        self._repository.save(key, question, options, fact.correct_id, explanation)
        return {"id": key, "question": question, "options": options}
