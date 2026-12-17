from ...pagination import PageQuery
from .repository import ListSeasonsRepository


class ListSeasonsHandler:
    def __init__(self, repository: ListSeasonsRepository) -> None:
        self._repository = repository

    def __call__(self, page: PageQuery) -> dict:
        return self._repository.list(page)
