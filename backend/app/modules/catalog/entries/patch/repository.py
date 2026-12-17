from sqlalchemy import update

from app.tables import entries

from ...repository import CatalogRepository, require_updated
from ..read_model import read_entry


class PatchEntryRepository(CatalogRepository):
    def update(self, item_id: int, changes: dict) -> dict:
        statement = (
            update(entries).where(entries.c.id == item_id).values(**changes).returning(entries.c.id)
        )
        require_updated(self.session.scalar(statement))
        return read_entry(self.session, item_id)
