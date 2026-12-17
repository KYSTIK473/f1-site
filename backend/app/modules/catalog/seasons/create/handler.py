from .dto import SeasonsCreate
from .repository import CreateSeasonRepository


class CreateSeasonHandler:
    def __init__(self, repository: CreateSeasonRepository) -> None:
        self._repository = repository

    def __call__(self, data: SeasonsCreate) -> dict:
        return self._repository.create(data.model_dump())
