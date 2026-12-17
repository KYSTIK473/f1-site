from sqlalchemy import func, select
from sqlalchemy.orm import Session


class CareerRefreshRepository:
    def __init__(self, session: Session):
        self.session = session

    def refresh(self) -> None:
        self.session.execute(select(func.refresh_driver_career()))
