from .repository import GetSeasonRepository


class GetSeasonHandler:
    def __init__(self, repository: GetSeasonRepository) -> None:
        self._repository = repository

    def __call__(self, item_id: int) -> dict:
        return self._repository.get(item_id)
