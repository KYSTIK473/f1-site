from .repository import DeleteConstructorRepository


class DeleteConstructorHandler:
    def __init__(self, repository: DeleteConstructorRepository) -> None:
        self._repository = repository

    def __call__(self, item_id: int) -> None:
        self._repository.delete(item_id)
