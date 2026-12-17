from dataclasses import dataclass

from .repository import PublishSessionRepository


@dataclass
class PublishSessionHandler:
    repository: PublishSessionRepository

    def __call__(self, sid: int, actor: str):
        self.repository.publish(sid, actor)
        return {"state": "published"}
