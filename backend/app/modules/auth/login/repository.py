from datetime import timedelta

from sqlalchemy import delete, func, insert, select
from sqlalchemy.orm import Session

from app.tables import admin_sessions, admin_users


class LoginRepository:
    def __init__(self, session: Session):
        self.session = session

    def credentials(self, username: str):
        query = select(admin_users.c.id, admin_users.c.password_hash).where(
            admin_users.c.username == username, admin_users.c.role == "admin"
        )
        return self.session.execute(query).mappings().one_or_none()

    def issue(self, user_id: int, token_hash: str, csrf_token: str):
        self.session.execute(delete(admin_sessions).where(admin_sessions.c.expires_at <= func.now()))
        self.session.execute(
            insert(admin_sessions).values(
                token_hash=token_hash,
                csrf_token=csrf_token,
                user_id=user_id,
                expires_at=func.now() + timedelta(hours=8),
            )
        )
