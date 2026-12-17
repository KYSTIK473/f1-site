from app.errors import InvalidInput

from .dto import ConstructorsPatch
from .repository import PatchConstructorRepository


class PatchConstructorHandler:
    def __init__(self, repository: PatchConstructorRepository) -> None:
        self._repository = repository

    def __call__(self, item_id: int, data: ConstructorsPatch) -> dict:
        changes = data.model_dump(exclude_unset=True)
        if not changes:
            raise InvalidInput("Укажите изменяемые поля")
        return self._repository.update(item_id, changes)
