from sqlalchemy import func, select, update

from app.tables import sessions

from ...repository import CatalogRepository, require_updated
from ..read_model import read_session


class PatchSessionRepository(CatalogRepository):
    def update(self, item_id: int, changes: dict) -> dict:
        statement = (
            update(sessions)
            .where(sessions.c.id == item_id)
            .values(**changes)
            .returning(sessions.c.id)
        )
        require_updated(self.session.scalar(statement))
        return read_session(self.session, item_id)

    def lock(self, item_id: int):
        statement = select(sessions).where(sessions.c.id == item_id).with_for_update()
        return self.session.execute(statement).mappings().one_or_none()

    def set_full_points(self, item_id: int, full_points: bool | None, actor: str) -> None:
        self.session.execute(select(func.set_session_full_points(item_id, full_points, actor)))

    def get(self, item_id: int) -> dict:
        return read_session(self.session, item_id)
