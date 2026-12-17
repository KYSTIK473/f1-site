from .dto import SessionsCreate
from .repository import CreateSessionRepository


class CreateSessionHandler:
    def __init__(self, repository: CreateSessionRepository) -> None:
        self._repository = repository

    def __call__(self, data: SessionsCreate) -> dict:
        return self._repository.create(data.model_dump())
