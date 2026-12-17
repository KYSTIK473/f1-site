from sqlalchemy import select
from sqlalchemy.orm import Session

from app.tables import circuits, v_driver_history

from ..rows import published_history, read_row

selection = select(circuits)


def read_circuit(db: Session, item_id: int) -> dict:
    card = read_row(db, selection.where(circuits.c.id == item_id))
    card["history"] = published_history(db, v_driver_history.c.circuit_id, item_id)
    return card
