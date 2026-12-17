from sqlalchemy import insert

from app.tables import rounds

from ...repository import CatalogRepository
from ..read_model import read_round


class CreateRoundRepository(CatalogRepository):
    def create(self, values: dict) -> dict:
        statement = insert(rounds).values(**values).returning(rounds.c.id)
        item_id = self.session.scalars(statement).one()
        return read_round(self.session, item_id)
