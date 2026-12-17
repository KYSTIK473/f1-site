from ...repository import CatalogRepository
from ..read_model import read_season


class GetSeasonRepository(CatalogRepository):
    def get(self, item_id: int) -> dict:
        return read_season(self.session, item_id)
