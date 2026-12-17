from sqlalchemy import select
from sqlalchemy.orm import Session

from app.tables import drivers, v_driver_history

from ..rows import published_history, read_row

selection = select(drivers)


def read_driver(db: Session, item_id: int) -> dict:
    card = read_row(db, selection.where(drivers.c.id == item_id))
    card["history"] = published_history(db, v_driver_history.c.driver_id, item_id)
    return card
