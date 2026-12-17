from .repository import ListConflictsRepository


class ListConflictsHandler:
    def __init__(self, repository: ListConflictsRepository):
        self.repository = repository

    def __call__(self, state: str | None, limit: int, offset: int):
        items, total = self.repository.page(state, limit, offset)
        return {"items": items, "total": total, "limit": limit, "offset": offset}
