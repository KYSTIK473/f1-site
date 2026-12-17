from sqlalchemy import case, select
from sqlalchemy.orm import Session

from app.tables import archive_omissions, circuits, rounds, seasons, sessions

from ..rows import read_row

selection = (
    select(rounds, seasons.c.year, circuits.c.name.label("circuit_name"))
    .select_from(rounds)
    .join(seasons, seasons.c.id == rounds.c.season_id)
    .join(circuits, circuits.c.id == rounds.c.circuit_id)
)


def read_round(db: Session, item_id: int) -> dict:
    card = read_row(db, selection.where(rounds.c.id == item_id))
    session_order = case({"qualifying": 1, "sprint": 2}, value=sessions.c.kind, else_=3)
    session_query = select(sessions).where(sessions.c.round_id == item_id).order_by(session_order)
    card["sessions"] = db.execute(session_query).mappings().all()
    omissions = (
        select(archive_omissions.c.kind, archive_omissions.c.reason)
        .where(archive_omissions.c.round_id == item_id)
        .order_by(archive_omissions.c.kind)
    )
    card["omissions"] = db.execute(omissions).mappings().all()
    return card
