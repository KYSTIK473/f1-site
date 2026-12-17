from app.errors import InvalidInput

from .dto import RoundsPatch
from .repository import PatchRoundRepository


class PatchRoundHandler:
    def __init__(self, repository: PatchRoundRepository) -> None:
        self._repository = repository

    def __call__(self, item_id: int, data: RoundsPatch) -> dict:
        changes = data.model_dump(exclude_unset=True)
        if not changes:
            raise InvalidInput("Укажите изменяемые поля")
        return self._repository.update(item_id, changes)
