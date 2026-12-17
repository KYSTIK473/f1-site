from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.tables import audit_log


@dataclass
class ListAuditRepository:
    session: Session

    def latest(self, limit: int):
        query = select(audit_log).order_by(audit_log.c.id.desc()).limit(limit)
        return self.session.execute(query).mappings().all()
