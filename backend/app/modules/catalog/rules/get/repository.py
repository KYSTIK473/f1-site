from ...repository import CatalogRepository
from ..read_model import read_rule


class GetRuleRepository(CatalogRepository):
    def get(self, item_id: int) -> dict:
        return read_rule(self.session, item_id)
