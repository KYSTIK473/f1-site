from .repository import DeleteSessionRepository


class DeleteSessionHandler:
    def __init__(self, repository: DeleteSessionRepository) -> None:
        self._repository = repository

    def __call__(self, item_id: int) -> None:
        self._repository.delete(item_id)
