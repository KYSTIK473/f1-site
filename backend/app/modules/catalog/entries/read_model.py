from sqlalchemy import select
from sqlalchemy.orm import Session

from app.tables import constructors, entries, seasons

from ..rows import read_row

selection = (
    select(entries, seasons.c.year, constructors.c.name.label("constructor_name"))
    .select_from(entries)
    .join(constructors, constructors.c.id == entries.c.constructor_id)
    .join(seasons, seasons.c.id == entries.c.season_id)
)


def read_entry(db: Session, item_id: int) -> dict:
    return read_row(db, selection.where(entries.c.id == item_id))
