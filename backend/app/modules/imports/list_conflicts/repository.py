from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.tables import import_conflicts

from ..columns import CONFLICT_FIELDS


class ListConflictsRepository:
    def __init__(self, session: Session):
        self.session = session

    def page(self, state: str | None, limit: int, offset: int):
        query = select(*CONFLICT_FIELDS)
        count = select(func.count()).select_from(import_conflicts)
        if state is not None:
            query = query.where(import_conflicts.c.state == state)
            count = count.where(import_conflicts.c.state == state)
        query = query.order_by(import_conflicts.c.id.desc()).limit(limit).offset(offset)
        rows = self.session.execute(query).mappings().all()
        return rows, self.session.scalar(count)
