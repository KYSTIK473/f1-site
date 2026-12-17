from sqlalchemy import Select, case, func, or_, select

from app.tables import archive_omissions, constructors, drivers, rounds, v_protocol

from ..ranking import championship_rank, race_finishes
from .dto import Group


def standings_query(season_id: int, group: Group) -> Select:
    p = v_protocol.c
    if group == "drivers":
        participant, identity = drivers, p.driver_id
    else:
        participant, identity = constructors, p.constructor_id

    races = (
        select(identity.label("id"), p.kind, p.position, p.historical_points, p.modern_points)
        .where(p.season_id == season_id, p.kind.in_(("race", "sprint")))
        .cte("races")
    )
    r = races.c
    historic_known = func.count(r.historical_points) == func.count()
    modern_known = func.count(r.modern_points) == func.count()
    totals = (
        select(
            r.id,
            race_finishes(r.kind, r.position).label("finishes"),
            case((historic_known, func.sum(r.historical_points))).label("points"),
            case((modern_known, func.sum(r.modern_points))).label("modern_points"),
            or_(~historic_known, ~modern_known).label("incomplete"),
        )
        .group_by(r.id)
        .cte("totals")
    )
    missing_protocol = (
        select(archive_omissions.c.round_id)
        .select_from(archive_omissions.join(rounds, rounds.c.id == archive_omissions.c.round_id))
        .where(rounds.c.season_id == season_id, archive_omissions.c.kind.in_(("race", "sprint")))
        .exists()
    )
    t = totals.c
    rank = championship_rank(t.points, t.finishes).label("rank")
    return (
        select(
            t.id,
            participant.c.name,
            rank,
            t.points,
            t.modern_points,
            or_(t.incomplete, missing_protocol).label("incomplete"),
        )
        .select_from(totals.outerjoin(participant, participant.c.id == t.id))
        .order_by(rank.nulls_last(), participant.c.name, t.id)
    )
