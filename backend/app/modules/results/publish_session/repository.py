from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.orm import Session


@dataclass
class PublishSessionRepository:
    session: Session

    def publish(self, session_id: int, actor: str) -> None:
        self.session.execute(select(func.publish_session(session_id, actor)))
