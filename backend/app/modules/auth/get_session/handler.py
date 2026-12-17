from app.errors import AuthenticationRequired

from ..session_repository import AdminSessionRepository


class GetSessionHandler:
    def __init__(self, repository: AdminSessionRepository):
        self.repository = repository

    def __call__(self, token: str):
        admin = self.repository.find_admin(token)
        if admin is None:
            raise AuthenticationRequired("Требуется вход администратора")
        return admin
