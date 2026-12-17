from sqlalchemy import update

from app.tables import constructors

from ...repository import CatalogRepository, require_updated
from ..read_model import read_constructor


class PatchConstructorRepository(CatalogRepository):
    def update(self, item_id: int, changes: dict) -> dict:
        statement = (
            update(constructors)
            .where(constructors.c.id == item_id)
            .values(**changes)
            .returning(constructors.c.id)
        )
        require_updated(self.session.scalar(statement))
        return read_constructor(self.session, item_id)
