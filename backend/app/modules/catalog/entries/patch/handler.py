from app.errors import InvalidInput

from .dto import EntriesPatch
from .repository import PatchEntryRepository


class PatchEntryHandler:
    def __init__(self, repository: PatchEntryRepository) -> None:
        self._repository = repository

    def __call__(self, item_id: int, data: EntriesPatch) -> dict:
        changes = data.model_dump(exclude_unset=True)
        if not changes:
            raise InvalidInput("Укажите изменяемые поля")
        return self._repository.update(item_id, changes)
