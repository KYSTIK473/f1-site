from ...repository import CatalogRepository
from ..read_model import read_circuit


class GetCircuitRepository(CatalogRepository):
    def get(self, item_id: int) -> dict:
        return read_circuit(self.session, item_id)
