from .repository import DeleteDriverRepository


class DeleteDriverHandler:
    def __init__(self, repository: DeleteDriverRepository) -> None:
        self._repository = repository

    def __call__(self, item_id: int) -> None:
        self._repository.delete(item_id)
