from .repository import GetCircuitRepository


class GetCircuitHandler:
    def __init__(self, repository: GetCircuitRepository) -> None:
        self._repository = repository

    def __call__(self, item_id: int) -> dict:
        return self._repository.get(item_id)
