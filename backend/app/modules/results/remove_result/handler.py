from dataclasses import dataclass

from .repository import RemoveResultRepository


@dataclass
class RemoveResultHandler:
    repository: RemoveResultRepository

    def __call__(self, sid: int, pid: int, actor: str):
        self.repository.remove(sid, pid, actor)
