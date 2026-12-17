from sqlalchemy import insert

from app.tables import entries

from ...repository import CatalogRepository
from ..read_model import read_entry


class CreateEntryRepository(CatalogRepository):
    def create(self, values: dict) -> dict:
        statement = insert(entries).values(**values).returning(entries.c.id)
        item_id = self.session.scalars(statement).one()
        return read_entry(self.session, item_id)
