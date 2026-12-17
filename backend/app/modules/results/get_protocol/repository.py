from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.tables import constructors, drivers, rule_sets, sessions, v_session_results


@dataclass
class GetProtocolRepository:
    session: Session

    def find_session(self, session_id: int):
        query = select(sessions).where(sessions.c.id == session_id)
        return self.session.execute(query).mappings().one_or_none()

    def results(self, session_id: int):
        results = v_session_results
        query = (
            select(
                results,
                drivers.c.name.label("driver_name"),
                constructors.c.name.label("constructor_name"),
            )
            .select_from(
                results.join(drivers, drivers.c.id == results.c.driver_id).join(
                    constructors, constructors.c.id == results.c.constructor_id
                )
            )
            .where(results.c.session_id == session_id)
            .order_by(results.c.position.nulls_last(), drivers.c.name, drivers.c.id)
        )
        return self.session.execute(query).mappings().all()

    def modern_year(self):
        return self.session.scalar(select(rule_sets.c.year).where(rule_sets.c.active))
