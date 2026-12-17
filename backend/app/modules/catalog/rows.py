from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.sql import ColumnElement, Select

from app.errors import NotFound
from app.tables import v_driver_history


def read_row(db: Session, selection: Select) -> dict:
    row = db.execute(selection).mappings().one_or_none()
    if row is None:
        raise NotFound("Запись не найдена")
    return dict(row)


def published_history(db: Session, id_column: ColumnElement, item_id: int):
    history = v_driver_history.c
    query = (
        select(
            history.year,
            history.season_id,
            history.round_id,
            history.round_name,
            history.round_number.label("number"),
            history.session_id,
            history.kind,
            history.position,
            history.status,
            history.driver_id,
            history.driver_name,
            history.constructor_id,
            history.constructor_name,
        )
        .where(id_column == item_id)
        .order_by(
            history.year.desc(),
            history.round_number.desc(),
            history.kind,
            history.position.nulls_last(),
            history.driver_id,
        )
    )
    return db.execute(query).mappings().all()
