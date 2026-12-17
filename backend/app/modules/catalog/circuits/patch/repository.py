from sqlalchemy import update

from app.tables import circuits

from ...repository import CatalogRepository, require_updated
from ..read_model import read_circuit


class PatchCircuitRepository(CatalogRepository):
    def update(self, item_id: int, changes: dict) -> dict:
        statement = (
            update(circuits)
            .where(circuits.c.id == item_id)
            .values(**changes)
            .returning(circuits.c.id)
        )
        require_updated(self.session.scalar(statement))
        return read_circuit(self.session, item_id)
