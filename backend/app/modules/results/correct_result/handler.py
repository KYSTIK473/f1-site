from dataclasses import dataclass

from .dto import Correction
from .repository import CorrectResultRepository


@dataclass
class CorrectResultHandler:
    repository: CorrectResultRepository

    def __call__(self, sid: int, pid: int, data: Correction, actor: str):
        self.repository.correct(sid, pid, data.values.as_patch(), actor)
        return {"participation_id": pid}
