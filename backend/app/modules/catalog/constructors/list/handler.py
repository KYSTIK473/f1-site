from ...pagination import PageQuery
from .repository import ListConstructorsRepository


class ListConstructorsHandler:
    def __init__(self, repository: ListConstructorsRepository) -> None:
        self._repository = repository

    def __call__(self, page: PageQuery) -> dict:
        return self._repository.list(page)
