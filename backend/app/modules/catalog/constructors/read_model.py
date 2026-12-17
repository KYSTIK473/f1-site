from sqlalchemy import select
from sqlalchemy.orm import Session

from app.tables import constructors, v_driver_history

from ..rows import published_history, read_row

previous = constructors.alias("previous")
selection = select(constructors, previous.c.name.label("predecessor_name")).outerjoin(
    previous, previous.c.id == constructors.c.predecessor_id
)


def read_constructor(db: Session, item_id: int) -> dict:
    card = read_row(db, selection.where(constructors.c.id == item_id))
    successors = (
        select(constructors.c.id, constructors.c.name)
        .where(constructors.c.predecessor_id == item_id)
        .order_by(constructors.c.name, constructors.c.id)
    )
    card["successors"] = db.execute(successors).mappings().all()
    card["history"] = published_history(db, v_driver_history.c.constructor_id, item_id)
    return card
