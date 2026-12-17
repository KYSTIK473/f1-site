from sqlalchemy import Select, case, func, select

from app.modules.standings.ranking import championship_rank, race_finishes
from app.tables import v_driver_history as history

from .history import in_season


def comparison(season_id: int | None) -> Select:
    h = history.c
    totals = (
        select(
            h.year,
            h.season_id,
            h.driver_name,
            race_finishes(h.kind, h.position).label("finishes"),
            case(
                (func.count() == func.count(h.historical_points), func.sum(h.historical_points))
            ).label("historic"),
            case((func.count() == func.count(h.modern_points), func.sum(h.modern_points))).label(
                "modern"
            ),
        )
        .where(h.kind.in_(("race", "sprint")), in_season(history, season_id))
        .group_by(h.year, h.season_id, h.driver_id, h.driver_name)
        .cte("totals")
    )

    t = totals.c
    places = select(
        totals,
        championship_rank(t.historic, t.finishes, t.season_id).label("old_rank"),
        championship_rank(t.modern, t.finishes, t.season_id).label("new_rank"),
    ).cte("places")
    p = places.c
    return select(
        p.year,
        p.driver_name,
        p.historic,
        p.modern,
        p.old_rank,
        p.new_rank,
        (p.old_rank - p.new_rank).label("change"),
    ).order_by(p.year.desc(), p.old_rank.nulls_last(), p.new_rank.nulls_last(), p.driver_name)
