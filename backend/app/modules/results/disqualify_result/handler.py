from dataclasses import dataclass

from .repository import DisqualifyResultRepository


@dataclass
class DisqualifyResultHandler:
    repository: DisqualifyResultRepository

    def __call__(self, sid: int, pid: int, actor: str):
        self.repository.disqualify(sid, pid, actor)
        return {"participation_id": pid}
