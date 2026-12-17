from sqlalchemy import Select, select

from app.tables import v_driver_history as history

from .history import in_season


def gains(season_id: int | None) -> Select:
    h = history.c
    gained = (h.grid - h.position).label("gained")
    return (
        select(h.year, h.round_name, h.driver_name, h.grid, h.position, gained)
        .where(h.kind == "race", h.grid > 0, h.grid > h.position, in_season(history, season_id))
        .order_by(gained.desc(), h.year, h.round_number, h.driver_name)
    )
