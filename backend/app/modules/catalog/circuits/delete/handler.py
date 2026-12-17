from .repository import DeleteCircuitRepository


class DeleteCircuitHandler:
    def __init__(self, repository: DeleteCircuitRepository) -> None:
        self._repository = repository

    def __call__(self, item_id: int) -> None:
        self._repository.delete(item_id)
