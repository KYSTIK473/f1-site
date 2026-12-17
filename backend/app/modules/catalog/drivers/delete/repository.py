from sqlalchemy import delete

from app.tables import drivers

from ...repository import CatalogRepository, require_updated


class DeleteDriverRepository(CatalogRepository):
    def delete(self, item_id: int) -> None:
        statement = delete(drivers).where(drivers.c.id == item_id).returning(drivers.c.id)
        require_updated(self.session.scalar(statement))
