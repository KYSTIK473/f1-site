from app.tables import rule_sets

from ...pagination import PageQuery
from ...repository import CatalogRepository, read_page
from ..read_model import selection


class ListRulesRepository(CatalogRepository):
    def list(self, page: PageQuery) -> dict:
        return read_page(
            self.session,
            selection,
            page,
            id_column=rule_sets.c.id,
            sort_columns=(rule_sets.c.id,),
            default_sort="id",
            search_column=rule_sets.c.name,
        )
