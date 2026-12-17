from sqlalchemy import delete

from app.tables import constructors

from ...repository import CatalogRepository, require_updated


class DeleteConstructorRepository(CatalogRepository):
    def delete(self, item_id: int) -> None:
        statement = (
            delete(constructors).where(constructors.c.id == item_id).returning(constructors.c.id)
        )
        require_updated(self.session.scalar(statement))
