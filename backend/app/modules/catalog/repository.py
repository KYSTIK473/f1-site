from sqlalchemy import func, select
from sqlalchemy.orm import Session
from sqlalchemy.sql import ColumnElement, Select

from app.errors import InvalidInput, NotFound

from .pagination import PageQuery


class CatalogRepository:
    def __init__(self, session: Session) -> None:
        self.session = session


def read_page(
    session: Session,
    selection: Select,
    page: PageQuery,
    *,
    id_column: ColumnElement,
    sort_columns: tuple[ColumnElement, ...],
    default_sort: str,
    search_column: ColumnElement,
    season_column: ColumnElement | None = None,
    round_column: ColumnElement | None = None,
) -> dict:
    sort = page.sort or default_sort
    allowed = {column.key: column for column in sort_columns}
    if sort not in allowed:
        raise InvalidInput("Недоступное поле сортировки")

    if page.q:
        selection = selection.where(search_column.ilike(f"%{page.q}%"))
    if season_column is not None and page.season_id is not None:
        selection = selection.where(season_column == page.season_id)
    if round_column is not None and page.round_id is not None:
        selection = selection.where(round_column == page.round_id)

    total = session.scalar(select(func.count()).select_from(selection.subquery()))
    ordering = allowed[sort].desc() if page.order == "desc" else allowed[sort].asc()
    query = selection.order_by(ordering.nulls_last(), id_column).limit(page.limit).offset(page.offset)
    items = session.execute(query).mappings().all()
    return {"items": items, "total": total, "limit": page.limit, "offset": page.offset}


def require_updated(item_id: int | None) -> None:
    if item_id is None:
        raise NotFound("Запись не найдена")
