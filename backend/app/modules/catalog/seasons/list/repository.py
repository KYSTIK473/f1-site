from sqlalchemy import func

from app.tables import seasons

from ...pagination import PageQuery
from ...repository import CatalogRepository, read_page
from ..read_model import selection


class ListSeasonsRepository(CatalogRepository):
    def list(self, page: PageQuery) -> dict:
        return read_page(
            self.session,
            selection,
            page,
            id_column=seasons.c.id,
            sort_columns=(
                seasons.c.id,
                seasons.c.year,
                seasons.c.name,
                seasons.c.rule_id,
            ),
            default_sort="year",
            search_column=func.concat(seasons.c.year, " ", seasons.c.name),
        )
