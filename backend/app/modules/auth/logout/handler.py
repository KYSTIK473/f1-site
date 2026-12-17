from ..tokens import digest_token
from .repository import LogoutRepository


class LogoutHandler:
    def __init__(self, repository: LogoutRepository):
        self.repository = repository

    def __call__(self, token: str) -> None:
        self.repository.revoke(digest_token(token))
