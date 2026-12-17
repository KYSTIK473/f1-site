from sqlalchemy import delete

from app.tables import circuits

from ...repository import CatalogRepository, require_updated


class DeleteCircuitRepository(CatalogRepository):
    def delete(self, item_id: int) -> None:
        statement = delete(circuits).where(circuits.c.id == item_id).returning(circuits.c.id)
        require_updated(self.session.scalar(statement))
