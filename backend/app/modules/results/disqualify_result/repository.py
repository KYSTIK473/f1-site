from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.orm import Session


@dataclass
class DisqualifyResultRepository:
    session: Session

    def disqualify(self, session_id: int, participation_id: int, actor: str) -> None:
        self.session.execute(select(func.disqualify_result(session_id, participation_id, actor)))
