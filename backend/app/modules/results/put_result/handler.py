from dataclasses import dataclass

from .dto import Result
from .repository import PutResultRepository


@dataclass
class PutResultHandler:
    repository: PutResultRepository

    def __call__(self, sid: int, data: Result, actor: str):
        pid = self.repository.put(sid, data.driver_id, data.entry_id, data.values.as_patch(), actor)
        return {"participation_id": pid}
