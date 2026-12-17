from .repository import GetRuleRepository


class GetRuleHandler:
    def __init__(self, repository: GetRuleRepository) -> None:
        self._repository = repository

    def __call__(self, item_id: int) -> dict:
        return self._repository.get(item_id)
