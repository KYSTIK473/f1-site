from ...repository import CatalogRepository
from ..read_model import read_driver


class GetDriverRepository(CatalogRepository):
    def get(self, item_id: int) -> dict:
        return read_driver(self.session, item_id)
