from ...repository import CatalogRepository
from ..read_model import read_round


class GetRoundRepository(CatalogRepository):
    def get(self, item_id: int) -> dict:
        return read_round(self.session, item_id)
