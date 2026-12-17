from app.errors import InvalidInput

from .dto import SeasonsPatch
from .repository import PatchSeasonRepository


class PatchSeasonHandler:
    def __init__(self, repository: PatchSeasonRepository) -> None:
        self._repository = repository

    def __call__(self, item_id: int, data: SeasonsPatch) -> dict:
        changes = data.model_dump(exclude_unset=True)
        if not changes:
            raise InvalidInput("Укажите изменяемые поля")
        return self._repository.update(item_id, changes)
