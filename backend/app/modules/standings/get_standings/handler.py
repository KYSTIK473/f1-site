from app.errors import NotFound

from .dto import Group
from .repository import StandingsRepository


class GetStandingsHandler:
    def __init__(self, repository: StandingsRepository):
        self.repository = repository

    def __call__(self, season_id: int, group: Group):
        if not self.repository.season_exists(season_id):
            raise NotFound("Сезон не найден")
        return {
            "items": self.repository.standings(season_id, group),
            "modern_year": self.repository.comparison_year(),
        }
