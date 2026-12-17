from sqlalchemy import select
from sqlalchemy.orm import Session

from app.tables import rule_sets, seasons

from .dto import Group
from .query import standings_query


class StandingsRepository:
    def __init__(self, session: Session):
        self.session = session

    def season_exists(self, season_id: int) -> bool:
        return (
            self.session.scalar(select(seasons.c.id).where(seasons.c.id == season_id)) is not None
        )

    def standings(self, season_id: int, group: Group):
        return self.session.execute(standings_query(season_id, group)).mappings().all()

    def comparison_year(self):
        return self.session.scalar(select(rule_sets.c.year).where(rule_sets.c.active))
