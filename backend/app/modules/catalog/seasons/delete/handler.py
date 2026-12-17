from .repository import DeleteSeasonRepository


class DeleteSeasonHandler:
    def __init__(self, repository: DeleteSeasonRepository) -> None:
        self._repository = repository

    def __call__(self, item_id: int) -> None:
        self._repository.delete(item_id)
