from ...pagination import PageQuery
from .repository import ListRoundsRepository


class ListRoundsHandler:
    def __init__(self, repository: ListRoundsRepository) -> None:
        self._repository = repository

    def __call__(self, page: PageQuery) -> dict:
        return self._repository.list(page)
