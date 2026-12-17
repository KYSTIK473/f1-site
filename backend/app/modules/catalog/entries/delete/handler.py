from .repository import DeleteEntryRepository


class DeleteEntryHandler:
    def __init__(self, repository: DeleteEntryRepository) -> None:
        self._repository = repository

    def __call__(self, item_id: int) -> None:
        self._repository.delete(item_id)
