from ...pagination import PageQuery
from .repository import ListEntriesRepository


class ListEntriesHandler:
    def __init__(self, repository: ListEntriesRepository) -> None:
        self._repository = repository

    def __call__(self, page: PageQuery) -> dict:
        return self._repository.list(page)
