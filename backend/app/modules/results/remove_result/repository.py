from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.orm import Session


@dataclass
class RemoveResultRepository:
    session: Session

    def remove(self, session_id: int, participation_id: int, actor: str) -> None:
        self.session.execute(select(func.remove_result(session_id, participation_id, actor)))
