from .repository import HealthRepository


class CheckHealthHandler:
    def __init__(self, repository: HealthRepository) -> None:
        self._repository = repository

    def __call__(self) -> dict:
        self._repository.ping()
        return {"status": "ok"}
