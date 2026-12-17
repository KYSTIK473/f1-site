from dataclasses import dataclass

from ..passwords import password_hash
from .repository import BootstrapRepository


@dataclass
class BootstrapHandler:
    repository: BootstrapRepository

    def __call__(self, username: str, password: str):
        if not username or len(password) < 12:
            raise ValueError("Укажите имя и пароль администратора длиной от 12 символов")
        user_id = self.repository.set_password(username, password_hash(password))
        self.repository.revoke_sessions(user_id)
