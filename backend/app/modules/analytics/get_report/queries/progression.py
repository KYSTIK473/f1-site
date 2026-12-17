from sqlalchemy import Select, and_, case, func, select

from app.modules.standings.ranking import championship_rank, race_finishes
from app.tables import v_driver_history as history

from .history import in_season


def progression(season_id: int | None) -> Select:
    h = history.c
    results = (
        select(
            h.year,
            h.season_id,
            h.round_number,
            h.driver_id,
            h.driver_name,
            h.kind,
            h.position,
            h.historical_points,
        )
        .where(h.kind.in_(("sprint", "race")), in_season(history, season_id))
        .cte("results")
    )
    s = results.c
    calendar = select(s.season_id, s.round_number).distinct().cte("calendar")
    c = calendar.c
    # Include every result up to this round, even when a driver skipped this round.
    running = (
        select(
            s.year,
            c.season_id,
            c.round_number,
            s.driver_id,
            s.driver_name,
            case(
                (func.count() == func.count(s.historical_points), func.sum(s.historical_points))
            ).label("points"),
            race_finishes(s.kind, s.position).label("finishes"),
        )
        .select_from(
            calendar.join(
                results, and_(s.season_id == c.season_id, s.round_number <= c.round_number)
            )
        )
        .group_by(s.year, c.season_id, c.round_number, s.driver_id, s.driver_name)
        .cte("running")
    )
    r = running.c
    ranked = select(
        running,
        championship_rank(r.points, r.finishes, r.season_id, r.round_number).label("place"),
        func.count(r.points).over(partition_by=r.season_id).label("known_scores"),
    ).cte("ranked")
    t = ranked.c
    previous_place = func.lag(t.place).over(
        partition_by=(t.season_id, t.driver_id), order_by=t.round_number
    )
    return (
        select(
            t.year,
            t.round_number,
            t.driver_name,
            t.points,
            t.place,
            (previous_place - t.place).label("change"),
        )
        .where(t.known_scores > 0)
        .order_by(t.year.desc(), t.round_number, t.place.nulls_last(), t.driver_name, t.driver_id)
    )
