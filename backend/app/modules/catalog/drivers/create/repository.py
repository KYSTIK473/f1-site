from sqlalchemy import insert

from app.tables import drivers

from ...repository import CatalogRepository
from ..read_model import read_driver


class CreateDriverRepository(CatalogRepository):
    def create(self, values: dict) -> dict:
        statement = insert(drivers).values(**values).returning(drivers.c.id)
        item_id = self.session.scalars(statement).one()
        return read_driver(self.session, item_id)
