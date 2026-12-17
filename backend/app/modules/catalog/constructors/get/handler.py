from .repository import GetConstructorRepository


class GetConstructorHandler:
    def __init__(self, repository: GetConstructorRepository) -> None:
        self._repository = repository

    def __call__(self, item_id: int) -> dict:
        return self._repository.get(item_id)
