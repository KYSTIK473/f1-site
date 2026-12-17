from app.tables import rounds, sessions

from ...pagination import PageQuery
from ...repository import CatalogRepository, read_page
from ..read_model import selection


class ListSessionsRepository(CatalogRepository):
    def list(self, page: PageQuery) -> dict:
        return read_page(
            self.session,
            selection,
            page,
            id_column=sessions.c.id,
            sort_columns=(
                sessions.c.id,
                sessions.c.round_id,
                sessions.c.kind,
                sessions.c.full_points,
            ),
            default_sort="id",
            search_column=rounds.c.name,
            season_column=rounds.c.season_id,
            round_column=sessions.c.round_id,
        )
