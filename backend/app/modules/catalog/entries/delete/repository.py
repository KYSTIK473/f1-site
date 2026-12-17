from sqlalchemy import delete

from app.tables import entries

from ...repository import CatalogRepository, require_updated


class DeleteEntryRepository(CatalogRepository):
    def delete(self, item_id: int) -> None:
        statement = delete(entries).where(entries.c.id == item_id).returning(entries.c.id)
        require_updated(self.session.scalar(statement))
