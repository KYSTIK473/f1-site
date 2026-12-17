from sqlalchemy import insert

from app.tables import seasons

from ...repository import CatalogRepository
from ..read_model import read_season


class CreateSeasonRepository(CatalogRepository):
    def create(self, values: dict) -> dict:
        statement = insert(seasons).values(**values).returning(seasons.c.id)
        item_id = self.session.scalars(statement).one()
        return read_season(self.session, item_id)
