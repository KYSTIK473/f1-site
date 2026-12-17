from .dto import RoundsCreate
from .repository import CreateRoundRepository


class CreateRoundHandler:
    def __init__(self, repository: CreateRoundRepository) -> None:
        self._repository = repository

    def __call__(self, data: RoundsCreate) -> dict:
        return self._repository.create(data.model_dump())
