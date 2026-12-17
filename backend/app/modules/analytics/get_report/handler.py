from app.errors import NotFound

from ..report_catalog import REPORTS
from .repository import ReportRepository

LABELS = {
    "year": "Сезон",
    "round_name": "Гран-при",
    "driver_name": "Пилот",
    "driver": "Первый пилот",
    "teammate": "Напарник",
    "meetings": "Встречи",
    "wins": "Победы",
    "grid": "Старт",
    "position": "Финиш",
    "gained": "Отыграно",
    "constructor_name": "Команда",
    "known": "Известный статус",
    "retirements": "Сходы",
    "dnf_pct": "Сходы, %",
    "qualified": "Квалификация",
    "circuit_name": "Трасса",
    "first_round": "Первый этап",
    "last_round": "Последний этап",
    "length": "Длина серии",
    "round_number": "Этап",
    "points": "Очки",
    "place": "Место",
    "change": "Смена места",
    "historic": "Исторические очки",
    "modern": "Современные очки",
    "old_rank": "Историческое место",
    "new_rank": "Современное место",
    "starts": "Старты",
    "podiums": "Подиумы",
}


class GetReportHandler:
    def __init__(self, repository: ReportRepository):
        self.repository = repository

    def __call__(self, key: str, season_id: int | None, limit: int, offset: int):
        if key not in REPORTS:
            raise NotFound("Отчёт не найден")
        columns, rows, total = self.repository.page(key, season_id, limit, offset)
        return {
            "columns": [
                {"key": column, "label": LABELS[column]}
                for column in columns
            ],
            "items": rows,
            "total": total,
            "limit": limit,
            "offset": offset,
            "refreshed_at": self.repository.career_refreshed_at() if key == "careers" else None,
        }
