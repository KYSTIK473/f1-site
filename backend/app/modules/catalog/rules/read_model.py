from sqlalchemy import select
from sqlalchemy.orm import Session

from app.tables import rule_sets

from ..rows import read_row

selection = select(rule_sets)


def read_rule(db: Session, item_id: int) -> dict:
    return read_row(db, selection.where(rule_sets.c.id == item_id))
