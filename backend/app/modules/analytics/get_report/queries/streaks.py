from sqlalchemy import Select, func, select

from app.tables import v_driver_history as history

from .history import in_season


def streaks(season_id: int | None) -> Select:
    h = history.c
    sequence = func.row_number().over(
        partition_by=(h.season_id, h.driver_id), order_by=h.round_number
    )
    starts = (
        select(
            h.year,
            h.season_id,
            h.driver_id,
            h.driver_name,
            h.round_number,
            (h.round_number - sequence).label("island"),
        )
        .where(h.kind == "race", h.historical_points > 0, in_season(history, season_id))
        .cte("starts")
    )
    s = starts.c
    first_round = func.min(s.round_number).label("first_round")
    length = func.count().label("length")
    return (
        select(
            s.year, s.driver_name, first_round, func.max(s.round_number).label("last_round"), length
        )
        .group_by(s.season_id, s.year, s.driver_id, s.driver_name, s.island)
        .order_by(length.desc(), s.year, first_round, s.driver_name)
    )
