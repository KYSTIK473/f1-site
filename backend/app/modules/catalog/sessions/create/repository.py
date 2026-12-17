from sqlalchemy import insert

from app.tables import sessions

from ...repository import CatalogRepository
from ..read_model import read_session


class CreateSessionRepository(CatalogRepository):
    def create(self, values: dict) -> dict:
        statement = insert(sessions).values(**values).returning(sessions.c.id)
        item_id = self.session.scalars(statement).one()
        return read_session(self.session, item_id)
