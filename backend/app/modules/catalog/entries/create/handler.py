from .dto import EntriesCreate
from .repository import CreateEntryRepository


class CreateEntryHandler:
    def __init__(self, repository: CreateEntryRepository) -> None:
        self._repository = repository

    def __call__(self, data: EntriesCreate) -> dict:
        return self._repository.create(data.model_dump())
