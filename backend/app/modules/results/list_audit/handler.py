from dataclasses import dataclass

from .repository import ListAuditRepository


@dataclass
class ListAuditHandler:
    repository: ListAuditRepository

    def __call__(self, limit: int):
        return {"items": self.repository.latest(limit)}
