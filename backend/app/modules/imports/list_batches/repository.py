from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.tables import import_batches

from ..columns import BATCH_FIELDS


class ListBatchesRepository:
    def __init__(self, session: Session):
        self.session = session

    def page(self, limit: int, offset: int):
        query = select(*BATCH_FIELDS).order_by(import_batches.c.id.desc()).limit(limit).offset(offset)
        rows = self.session.execute(query).mappings().all()
        total = self.session.scalar(select(func.count()).select_from(import_batches))
        return rows, total
