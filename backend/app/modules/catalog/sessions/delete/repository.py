from sqlalchemy import delete

from app.tables import sessions

from ...repository import CatalogRepository, require_updated


class DeleteSessionRepository(CatalogRepository):
    def delete(self, item_id: int) -> None:
        statement = delete(sessions).where(sessions.c.id == item_id).returning(sessions.c.id)
        require_updated(self.session.scalar(statement))
