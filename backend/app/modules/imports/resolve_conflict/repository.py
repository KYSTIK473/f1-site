from datetime import date

from sqlalchemy import delete, func, literal, select, update
from sqlalchemy.dialects.postgresql import JSONB

from app.tables import import_conflicts, manual_fields, participations, sessions

from ..columns import CONFLICT_FIELDS, IMPORT_TABLES
from ..database import ImportSession, lock_source


class ResolveConflictRepository:
    def __init__(self, session: ImportSession):
        self.session = session

    def lock_conflict(self, conflict_id):
        source = self.session.scalar(
            select(import_conflicts.c.source).where(import_conflicts.c.id == conflict_id)
        )
        if source is None:
            return None
        lock_source(self.session, source)
        query = select(import_conflicts).where(import_conflicts.c.id == conflict_id).with_for_update()
        return self.session.execute(query).mappings().one()

    def catalog_value_for_update(self, entity, field, obj_id):
        table = IMPORT_TABLES[entity]
        query = (
            select(func.to_jsonb(table.c[field], type_=JSONB)).where(table.c.id == obj_id).with_for_update()
        )
        return self.session.execute(query).one_or_none()

    def set_catalog_value(self, entity, field, obj_id, value, actor):
        if entity == "sessions" and field == "full_points":
            self.session.execute(select(func.set_session_full_points(obj_id, value, actor)))
        else:
            table = IMPORT_TABLES[entity]
            if entity == "rounds" and field == "race_date" and value is not None:
                value = date.fromisoformat(value)
            self.session.execute(update(table).where(table.c.id == obj_id).values({field: value}))

    def lock_result_session(self, obj_id):
        p = participations.c
        query = (
            select(p.driver_id, p.entry_id, p.session_id, sessions.c.state)
            .select_from(participations.join(sessions, sessions.c.id == p.session_id))
            .where(p.id == obj_id)
            .with_for_update(of=sessions)
        )
        return self.session.execute(query).mappings().one_or_none()

    def result_value(self, entity, field, obj_id):
        table = IMPORT_TABLES[entity]
        key = table.c.id if entity == "participations" else table.c.participation_id
        return self.session.scalars(select(table.c[field]).where(key == obj_id)).one()

    def change_entry_or_draft_result(self, session_id, driver_id, entry_id, patch, actor):
        self.session.execute(
            select(func.import_result(session_id, driver_id, entry_id, literal(patch, JSONB), actor))
        )

    def disqualify(self, session_id, obj_id, actor):
        self.session.execute(select(func.disqualify_result(session_id, obj_id, actor)))

    def correct(self, session_id, obj_id, patch, actor):
        self.session.execute(select(func.correct_result(session_id, obj_id, literal(patch, JSONB), actor)))

    def release_manual_field(self, entity, obj_id, field):
        columns = manual_fields.c
        self.session.execute(
            delete(manual_fields).where(
                columns.entity == entity,
                columns.entity_id == obj_id,
                columns.field == field,
            )
        )

    def mark_resolved(self, conflict_id, state, actor):
        query = (
            update(import_conflicts)
            .where(import_conflicts.c.id == conflict_id)
            .values(state=state, resolved_at=func.now(), resolved_by=actor)
            .returning(*CONFLICT_FIELDS)
        )
        return self.session.execute(query).mappings().one()
