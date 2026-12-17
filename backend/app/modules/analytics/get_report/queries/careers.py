from sqlalchemy import Select, select

from app.tables import driver_career, drivers, v_protocol


def careers(season_id: int | None) -> Select:
    c = driver_career.c
    query = select(
        drivers.c.name.label("driver_name"),
        c.starts,
        c.wins,
        c.podiums,
    ).select_from(driver_career.join(drivers, drivers.c.id == c.driver_id))
    if season_id is not None:
        participation = select(v_protocol.c.driver_id).where(
            v_protocol.c.driver_id == c.driver_id,
            v_protocol.c.season_id == season_id,
        )
        query = query.where(participation.exists())
    return query.order_by(c.wins.desc(), c.podiums.desc(), drivers.c.name)
