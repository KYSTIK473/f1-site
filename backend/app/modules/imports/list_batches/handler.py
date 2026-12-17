from .repository import ListBatchesRepository


class ListBatchesHandler:
    def __init__(self, repository: ListBatchesRepository):
        self.repository = repository

    def __call__(self, limit: int, offset: int):
        items, total = self.repository.page(limit, offset)
        return {"items": items, "total": total, "limit": limit, "offset": offset}
