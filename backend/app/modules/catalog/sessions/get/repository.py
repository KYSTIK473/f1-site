from ...repository import CatalogRepository
from ..read_model import read_session


class GetSessionRepository(CatalogRepository):
    def get(self, item_id: int) -> dict:
        return read_session(self.session, item_id)
