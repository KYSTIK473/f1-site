from ...pagination import PageQuery
from .repository import ListDriversRepository


class ListDriversHandler:
    def __init__(self, repository: ListDriversRepository) -> None:
        self._repository = repository

    def __call__(self, page: PageQuery) -> dict:
        return self._repository.list(page)
