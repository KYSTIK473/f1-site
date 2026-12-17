from decimal import Decimal

from sqlalchemy import Select, func, literal, select

from app.tables import result_statuses
from app.tables import v_driver_history as history

from .history import in_season


def reliability(season_id: int | None) -> Select:
    h = history.c
    statuses = result_statuses.c
    retirements = func.count().filter(h.status == "dnf").label("retirements")
    starts = func.count().filter(statuses.confirms_start)
    percentage = literal(Decimal("100.0")) * retirements / func.nullif(starts, 0)
    return (
        select(
            h.constructor_name,
            func.count(h.status).label("known"),
            starts.label("starts"),
            retirements,
            func.round(percentage, 1).label("dnf_pct"),
        )
        .select_from(history.outerjoin(result_statuses, statuses.code == h.status))
        .where(h.kind == "race", in_season(history, season_id))
        .group_by(h.constructor_id, h.constructor_name)
        .order_by(retirements.desc(), h.constructor_name)
    )
