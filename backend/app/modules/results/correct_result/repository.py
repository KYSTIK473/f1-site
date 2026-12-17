from dataclasses import dataclass

from sqlalchemy import func, literal, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Session


@dataclass
class CorrectResultRepository:
    session: Session

    def correct(self, session_id: int, participation_id: int, patch: dict, actor: str) -> None:
        self.session.execute(
            select(
                func.correct_result(session_id, participation_id, literal(patch, type_=JSONB), actor)
            )
        )
