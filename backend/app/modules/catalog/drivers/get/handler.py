from .repository import GetDriverRepository


class GetDriverHandler:
    def __init__(self, repository: GetDriverRepository) -> None:
        self._repository = repository

    def __call__(self, item_id: int) -> dict:
        return self._repository.get(item_id)
