from sqlalchemy import update

from app.tables import drivers

from ...repository import CatalogRepository, require_updated
from ..read_model import read_driver


class PatchDriverRepository(CatalogRepository):
    def update(self, item_id: int, changes: dict) -> dict:
        statement = (
            update(drivers).where(drivers.c.id == item_id).values(**changes).returning(drivers.c.id)
        )
        require_updated(self.session.scalar(statement))
        return read_driver(self.session, item_id)
