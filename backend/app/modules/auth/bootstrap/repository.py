from dataclasses import dataclass

from sqlalchemy import delete
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.tables import admin_sessions, admin_users


@dataclass
class BootstrapRepository:
    session: Session

    def set_password(self, username: str, encoded: str) -> int:
        upsert = insert(admin_users).values(username=username, password_hash=encoded)
        query = upsert.on_conflict_do_update(
            index_elements=[admin_users.c.username],
            set_={"password_hash": upsert.excluded.password_hash},
        ).returning(admin_users.c.id)
        return self.session.execute(query).scalar_one()

    def revoke_sessions(self, user_id: int):
        self.session.execute(delete(admin_sessions).where(admin_sessions.c.user_id == user_id))
