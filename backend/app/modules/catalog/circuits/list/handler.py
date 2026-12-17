from ...pagination import PageQuery
from .repository import ListCircuitsRepository


class ListCircuitsHandler:
    def __init__(self, repository: ListCircuitsRepository) -> None:
        self._repository = repository

    def __call__(self, page: PageQuery) -> dict:
        return self._repository.list(page)
