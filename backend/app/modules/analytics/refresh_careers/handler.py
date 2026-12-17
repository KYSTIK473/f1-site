from .repository import CareerRefreshRepository


class RefreshCareersHandler:
    def __init__(self, repository: CareerRefreshRepository):
        self.repository = repository

    def __call__(self):
        self.repository.refresh()
        return {"refreshed": True}
