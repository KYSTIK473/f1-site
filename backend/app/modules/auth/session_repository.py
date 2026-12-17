from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.tables import admin_sessions, admin_users

from .tokens import digest_token


class AdminSessionRepository:
    def __init__(self, session: Session):
        self.session = session

    def find_admin(self, token: str):
        if not token or len(token) > 200:
            return None
        query = (
            select(admin_users.c.username, admin_sessions.c.csrf_token)
            .select_from(admin_sessions.join(admin_users))
            .where(
                admin_sessions.c.token_hash == digest_token(token),
                admin_sessions.c.expires_at > func.now(),
                admin_users.c.role == "admin",
            )
        )
        row = self.session.execute(query).mappings().one_or_none()
        return dict(row) if row else None

    def set_actor(self, username: str) -> None:
        self.session.execute(select(func.set_config("f1.actor", username, True)))
