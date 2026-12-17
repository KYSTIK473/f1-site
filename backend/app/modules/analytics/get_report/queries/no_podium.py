from sqlalchemy import Select, or_, select

from app.tables import v_driver_history as history

from .history import in_season


def no_podium(season_id: int | None) -> Select:
    h = history.c
    races = (
        select(h.circuit_id, h.circuit_name, h.driver_id, h.driver_name, h.position, h.status)
        .where(h.kind == "race", in_season(history, season_id))
        .cte("races")
    )
    finish = races.alias("other_finish").c
    same_driver_at_circuit = select(finish.position).where(
        finish.driver_id == races.c.driver_id,
        finish.circuit_id == races.c.circuit_id,
    )
    podium = same_driver_at_circuit.where(finish.position <= 3)
    missing_position = same_driver_at_circuit.where(
        finish.position.is_(None),
        or_(finish.status.is_(None), finish.status.in_(("finished", "classified"))),
    )
    return (
        select(races.c.circuit_name, races.c.driver_name)
        .distinct()
        .where(races.c.position.is_not(None), ~podium.exists(), ~missing_position.exists())
        .order_by(races.c.circuit_name, races.c.driver_name)
    )
