from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.tables import admin_sessions


class LogoutRepository:
    def __init__(self, session: Session):
        self.session = session

    def revoke(self, token_hash: str):
        self.session.execute(delete(admin_sessions).where(admin_sessions.c.token_hash == token_hash))
