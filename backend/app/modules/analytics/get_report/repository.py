from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.tables import report_refresh

from .queries import QUERIES


class ReportRepository:
    def __init__(self, session: Session):
        self.session = session

    def page(self, key: str, season_id: int | None, limit: int, offset: int):
        statement = QUERIES[key](season_id)
        rows = self.session.execute(statement.limit(limit).offset(offset)).mappings().all()
        total = self.session.scalar(
            select(func.count()).select_from(statement.order_by(None).subquery())
        )
        return statement.selected_columns.keys(), rows, total

    def career_refreshed_at(self):
        return self.session.scalar(
            select(report_refresh.c.refreshed_at).where(report_refresh.c.name == "driver_career")
        )
