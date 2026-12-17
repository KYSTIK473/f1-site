from app.tables import drivers

from ...pagination import PageQuery
from ...repository import CatalogRepository, read_page
from ..read_model import selection


class ListDriversRepository(CatalogRepository):
    def list(self, page: PageQuery) -> dict:
        return read_page(
            self.session,
            selection,
            page,
            id_column=drivers.c.id,
            sort_columns=(
                drivers.c.id,
                drivers.c.name,
                drivers.c.nationality,
            ),
            default_sort="name",
            search_column=drivers.c.name,
        )
