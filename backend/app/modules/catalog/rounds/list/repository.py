from app.tables import rounds

from ...pagination import PageQuery
from ...repository import CatalogRepository, read_page
from ..read_model import selection


class ListRoundsRepository(CatalogRepository):
    def list(self, page: PageQuery) -> dict:
        return read_page(
            self.session,
            selection,
            page,
            id_column=rounds.c.id,
            sort_columns=(
                rounds.c.id,
                rounds.c.name,
                rounds.c.season_id,
                rounds.c.circuit_id,
                rounds.c.number,
                rounds.c.race_date,
            ),
            default_sort="number",
            search_column=rounds.c.name,
            season_column=rounds.c.season_id,
        )
