from .dto import DriversCreate
from .repository import CreateDriverRepository


class CreateDriverHandler:
    def __init__(self, repository: CreateDriverRepository) -> None:
        self._repository = repository

    def __call__(self, data: DriversCreate) -> dict:
        return self._repository.create(data.model_dump())
