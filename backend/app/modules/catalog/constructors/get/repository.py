from ...repository import CatalogRepository
from ..read_model import read_constructor


class GetConstructorRepository(CatalogRepository):
    def get(self, item_id: int) -> dict:
        return read_constructor(self.session, item_id)
