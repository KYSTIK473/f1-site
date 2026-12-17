from sqlalchemy import update

from app.tables import rounds

from ...repository import CatalogRepository, require_updated
from ..read_model import read_round


class PatchRoundRepository(CatalogRepository):
    def update(self, item_id: int, changes: dict) -> dict:
        statement = (
            update(rounds).where(rounds.c.id == item_id).values(**changes).returning(rounds.c.id)
        )
        require_updated(self.session.scalar(statement))
        return read_round(self.session, item_id)
