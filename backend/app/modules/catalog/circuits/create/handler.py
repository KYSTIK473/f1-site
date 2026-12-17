from .dto import CircuitsCreate
from .repository import CreateCircuitRepository


class CreateCircuitHandler:
    def __init__(self, repository: CreateCircuitRepository) -> None:
        self._repository = repository

    def __call__(self, data: CircuitsCreate) -> dict:
        return self._repository.create(data.model_dump())
