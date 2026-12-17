from sqlalchemy import delete

from app.tables import seasons

from ...repository import CatalogRepository, require_updated


class DeleteSeasonRepository(CatalogRepository):
    def delete(self, item_id: int) -> None:
        statement = delete(seasons).where(seasons.c.id == item_id).returning(seasons.c.id)
        require_updated(self.session.scalar(statement))
