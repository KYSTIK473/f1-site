from sqlalchemy import insert

from app.tables import constructors

from ...repository import CatalogRepository
from ..read_model import read_constructor


class CreateConstructorRepository(CatalogRepository):
    def create(self, values: dict) -> dict:
        statement = insert(constructors).values(**values).returning(constructors.c.id)
        item_id = self.session.scalars(statement).one()
        return read_constructor(self.session, item_id)
