from .repository import GetEntryRepository


class GetEntryHandler:
    def __init__(self, repository: GetEntryRepository) -> None:
        self._repository = repository

    def __call__(self, item_id: int) -> dict:
        return self._repository.get(item_id)
