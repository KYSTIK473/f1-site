from uuid import UUID

from app.errors import Conflict, InvalidInput, NotFound

from .repository import AnswerQuestionRepository


class AnswerQuestionHandler:
    def __init__(self, repository: AnswerQuestionRepository) -> None:
        self._repository = repository

    def __call__(self, key: UUID, driver_id: int) -> dict:
        question = self._repository.lock_question(key)
        if question is None:
            raise NotFound("Вопрос истёк или не найден")
        if driver_id not in {option["id"] for option in question["options"]}:
            raise InvalidInput("Выберите один из предложенных вариантов")
        if question["answer"] is not None and question["answer"] != driver_id:
            raise Conflict("Ответ уже принят")
        self._repository.record_answer(key, driver_id)
        return {
            "correct": driver_id == question["correct_driver_id"],
            "correct_driver_id": question["correct_driver_id"],
            "explanation": question["explanation"],
        }
