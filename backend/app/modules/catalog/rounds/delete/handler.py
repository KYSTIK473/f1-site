from .repository import DeleteRoundRepository


class DeleteRoundHandler:
    def __init__(self, repository: DeleteRoundRepository) -> None:
        self._repository = repository

    def __call__(self, item_id: int) -> None:
        self._repository.delete(item_id)
