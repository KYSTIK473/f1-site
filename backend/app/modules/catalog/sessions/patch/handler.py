from app.errors import Conflict, InvalidInput

from .dto import SessionsPatch
from .repository import PatchSessionRepository


class PatchSessionHandler:
    def __init__(self, repository: PatchSessionRepository) -> None:
        self._repository = repository

    def __call__(self, item_id: int, data: SessionsPatch, actor: str) -> dict:
        changes = data.model_dump(exclude_unset=True)
        if not changes:
            raise InvalidInput("Укажите изменяемые поля")
        if "full_points" in changes:
            current = self._repository.lock(item_id)
            if current and current["state"] == "published":
                for field in ("round_id", "kind"):
                    if field in changes and changes[field] != current[field]:
                        raise Conflict("У опубликованной сессии закреплены этап и тип")
                if changes["full_points"] != current["full_points"]:
                    self._repository.set_full_points(item_id, changes["full_points"], actor)
                return self._repository.get(item_id)
        return self._repository.update(item_id, changes)
