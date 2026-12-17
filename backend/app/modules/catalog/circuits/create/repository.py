from sqlalchemy import insert

from app.tables import circuits

from ...repository import CatalogRepository
from ..read_model import read_circuit


class CreateCircuitRepository(CatalogRepository):
    def create(self, values: dict) -> dict:
        statement = insert(circuits).values(**values).returning(circuits.c.id)
        item_id = self.session.scalars(statement).one()
        return read_circuit(self.session, item_id)
