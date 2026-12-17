from sqlalchemy import Select, and_, func, select

from app.tables import v_driver_history

from .history import in_season


def grid(season_id: int | None) -> Select:
    race = v_driver_history.alias("race")
    qualifying = v_driver_history.alias("qualifying")
    r, q = race.c, qualifying.c
    # Zero encodes a pit-lane start, which has no place on the starting grid.
    grid_place = func.nullif(r.grid, 0)
    return (
        select(
            r.year,
            r.round_name,
            r.driver_name,
            q.position.label("qualified"),
            r.grid,
            (q.position - grid_place).label("gained"),
        )
        .select_from(
            race.outerjoin(
                qualifying,
                and_(
                    q.round_id == r.round_id,
                    q.driver_id == r.driver_id,
                    q.kind == "qualifying",
                ),
            )
        )
        .where(r.kind == "race", in_season(race, season_id))
        .order_by(
            r.year.desc(), r.round_number, grid_place.nulls_last(), r.grid.nulls_last(), r.driver_name
        )
    )
