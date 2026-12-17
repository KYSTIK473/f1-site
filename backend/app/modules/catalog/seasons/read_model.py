from sqlalchemy import select
from sqlalchemy.orm import Session

from app.tables import seasons

from ..rows import read_row

selection = select(seasons)


def read_season(db: Session, item_id: int) -> dict:
    return read_row(db, selection.where(seasons.c.id == item_id))
