from app.tables import constructors

from ...pagination import PageQuery
from ...repository import CatalogRepository, read_page
from ..read_model import selection


class ListConstructorsRepository(CatalogRepository):
    def list(self, page: PageQuery) -> dict:
        return read_page(
            self.session,
            selection,
            page,
            id_column=constructors.c.id,
            sort_columns=(
                constructors.c.id,
                constructors.c.name,
                constructors.c.predecessor_id,
            ),
            default_sort="name",
            search_column=constructors.c.name,
        )
