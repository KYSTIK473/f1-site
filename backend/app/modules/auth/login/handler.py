import secrets
from base64 import b64decode

from app.errors import AuthenticationRequired

from ..passwords import password_hash
from ..tokens import digest_token
from .repository import LoginRepository


class LoginHandler:
    def __init__(self, repository: LoginRepository):
        self.repository = repository

    def __call__(self, username: str, password: str) -> tuple[str, str]:
        user = self.repository.credentials(username)
        salt = b64decode(user["password_hash"])[:16] if user else bytes(16)
        candidate = password_hash(password, salt)
        if user is None or not secrets.compare_digest(user["password_hash"], candidate):
            raise AuthenticationRequired("Неверное имя или пароль")
        token, csrf = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
        self.repository.issue(user["id"], digest_token(token), csrf)
        return token, csrf
