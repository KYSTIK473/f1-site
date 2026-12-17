from app.errors import InvalidInput

from .dto import CircuitsPatch
from .repository import PatchCircuitRepository


class PatchCircuitHandler:
    def __init__(self, repository: PatchCircuitRepository) -> None:
        self._repository = repository

    def __call__(self, item_id: int, data: CircuitsPatch) -> dict:
        changes = data.model_dump(exclude_unset=True)
        if not changes:
            raise InvalidInput("Укажите изменяемые поля")
        return self._repository.update(item_id, changes)
