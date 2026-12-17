from dataclasses import dataclass

from app.errors import AccessDenied, NotFound

from .repository import GetProtocolRepository


@dataclass
class GetProtocolHandler:
    repository: GetProtocolRepository

    def __call__(self, session_id: int, is_admin: bool):
        session = self.repository.find_session(session_id)
        if session is None:
            raise NotFound("Сессия не найдена")
        if session["state"] == "draft" and not is_admin:
            raise AccessDenied("Черновик доступен администратору")
        return {
            "session": session,
            "items": self.repository.results(session_id),
            "modern_year": self.repository.modern_year(),
        }
