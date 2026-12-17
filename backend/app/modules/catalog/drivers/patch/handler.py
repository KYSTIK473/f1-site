from app.errors import InvalidInput

from .dto import DriversPatch
from .repository import PatchDriverRepository


class PatchDriverHandler:
    def __init__(self, repository: PatchDriverRepository) -> None:
        self._repository = repository

    def __call__(self, item_id: int, data: DriversPatch) -> dict:
        changes = data.model_dump(exclude_unset=True)
        if not changes:
            raise InvalidInput("Укажите изменяемые поля")
        return self._repository.update(item_id, changes)
