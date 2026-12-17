from ...pagination import PageQuery
from .repository import ListRulesRepository


class ListRulesHandler:
    def __init__(self, repository: ListRulesRepository) -> None:
        self._repository = repository

    def __call__(self, page: PageQuery) -> dict:
        return self._repository.list(page)
