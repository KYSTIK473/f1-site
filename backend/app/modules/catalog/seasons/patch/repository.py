from sqlalchemy import update

from app.tables import seasons

from ...repository import CatalogRepository, require_updated
from ..read_model import read_season


class PatchSeasonRepository(CatalogRepository):
    def update(self, item_id: int, changes: dict) -> dict:
        statement = (
            update(seasons).where(seasons.c.id == item_id).values(**changes).returning(seasons.c.id)
        )
        require_updated(self.session.scalar(statement))
        return read_season(self.session, item_id)
