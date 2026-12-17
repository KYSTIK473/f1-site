from ...repository import CatalogRepository
from ..read_model import read_entry


class GetEntryRepository(CatalogRepository):
    def get(self, item_id: int) -> dict:
        return read_entry(self.session, item_id)
