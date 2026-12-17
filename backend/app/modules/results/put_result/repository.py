from dataclasses import dataclass

from sqlalchemy import func, literal, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Session


@dataclass
class PutResultRepository:
    session: Session

    def put(self, session_id: int, driver_id: int, entry_id: int, patch: dict, actor: str) -> int:
        return self.session.execute(
            select(func.put_result(session_id, driver_id, entry_id, literal(patch, type_=JSONB), actor))
        ).scalar_one()
