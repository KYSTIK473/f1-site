from ...pagination import PageQuery
from .repository import ListSessionsRepository


class ListSessionsHandler:
    def __init__(self, repository: ListSessionsRepository) -> None:
        self._repository = repository

    def __call__(self, page: PageQuery) -> dict:
        return self._repository.list(page)
