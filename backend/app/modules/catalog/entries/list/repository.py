from app.tables import constructors, entries

from ...pagination import PageQuery
from ...repository import CatalogRepository, read_page
from ..read_model import selection


class ListEntriesRepository(CatalogRepository):
    def list(self, page: PageQuery) -> dict:
        return read_page(
            self.session,
            selection,
            page,
            id_column=entries.c.id,
            sort_columns=(
                entries.c.id,
                entries.c.season_id,
                entries.c.constructor_id,
            ),
            default_sort="id",
            search_column=constructors.c.name,
            season_column=entries.c.season_id,
        )
