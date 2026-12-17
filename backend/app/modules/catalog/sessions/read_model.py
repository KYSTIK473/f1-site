from sqlalchemy import select
from sqlalchemy.orm import Session

from app.tables import rounds, sessions

from ..rows import read_row

selection = select(sessions, rounds.c.name.label("round_name"), rounds.c.season_id).join(
    rounds, rounds.c.id == sessions.c.round_id
)


def read_session(db: Session, item_id: int) -> dict:
    return read_row(db, selection.where(sessions.c.id == item_id))
