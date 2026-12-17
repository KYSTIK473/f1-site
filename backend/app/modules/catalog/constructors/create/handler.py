from .dto import ConstructorsCreate
from .repository import CreateConstructorRepository


class CreateConstructorHandler:
    def __init__(self, repository: CreateConstructorRepository) -> None:
        self._repository = repository

    def __call__(self, data: ConstructorsCreate) -> dict:
        return self._repository.create(data.model_dump())
