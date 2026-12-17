from app.tables import circuits

from ...pagination import PageQuery
from ...repository import CatalogRepository, read_page
from ..read_model import selection


class ListCircuitsRepository(CatalogRepository):
    def list(self, page: PageQuery) -> dict:
        return read_page(
            self.session,
            selection,
            page,
            id_column=circuits.c.id,
            sort_columns=(
                circuits.c.id,
                circuits.c.name,
                circuits.c.country,
            ),
            default_sort="name",
            search_column=circuits.c.name,
        )
