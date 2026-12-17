from sqlalchemy import delete

from app.tables import rounds

from ...repository import CatalogRepository, require_updated


class DeleteRoundRepository(CatalogRepository):
    def delete(self, item_id: int) -> None:
        statement = delete(rounds).where(rounds.c.id == item_id).returning(rounds.c.id)
        require_updated(self.session.scalar(statement))
