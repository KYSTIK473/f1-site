from sqlalchemy import Select, and_, func, select

from app.tables import v_driver_history

from .history import in_season


def duels(season_id: int | None) -> Select:
    first = v_driver_history.alias("first_driver")
    second = v_driver_history.alias("teammate")
    a, b = first.c, second.c
    meetings = func.count().label("meetings")
    return (
        select(
            a.driver_name.label("driver"),
            b.driver_name.label("teammate"),
            meetings,
            func.count().filter(a.position < b.position).label("wins"),
        )
        .select_from(
            first.join(
                second,
                and_(
                    a.session_id == b.session_id,
                    a.entry_id == b.entry_id,
                    a.driver_id < b.driver_id,
                ),
            )
        )
        .where(
            a.kind == "race",
            a.position.is_not(None),
            b.position.is_not(None),
            in_season(first, season_id),
        )
        .group_by(a.driver_id, b.driver_id, a.driver_name, b.driver_name)
        .having(meetings >= 1)
        .order_by(meetings.desc(), a.driver_name, b.driver_name)
    )
