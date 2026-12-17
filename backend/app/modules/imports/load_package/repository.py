from datetime import date

from sqlalchemy import delete, func, insert, literal, select, update
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.tables import (
    archive_omissions,
    entries,
    import_batches,
    import_conflicts,
    import_keys,
    manual_fields,
    participations,
    sessions,
)

from ..columns import BATCH_FIELDS, CATALOG, IMPORT_TABLES, RESULTS
from ..database import ImportSession, lock_source


class LoadPackageRepository:
    def __init__(self, session: ImportSession):
        self.session = session

    def create_batch(self, filename):
        return self.session.scalar(
            insert(import_batches)
            .values(source="unknown", filename=filename, state="running")
            .returning(import_batches.c.id)
        )

    def batch(self, batch_id):
        query = select(*BATCH_FIELDS).where(import_batches.c.id == batch_id)
        return dict(self.session.execute(query).mappings().one())

    def mark_batch(self, batch_id, **attributes):
        self.session.execute(
            update(import_batches).where(import_batches.c.id == batch_id).values(**attributes)
        )

    def begin_import(self, source):
        lock_source(self.session, source)
        self.session.execute(select(func.set_config("f1.importing", "on", True)))
        query = select(import_keys.c.entity, import_keys.c.external_key, import_keys.c.entity_id).where(
            import_keys.c.source == source
        )
        return {(row.entity, row.external_key): row.entity_id for row in self.session.execute(query)}

    def finish_import(self):
        self.session.execute(select(func.set_config("f1.importing", "off", True)))

    def refresh_careers(self):
        self.session.execute(select(func.refresh_driver_career()))

    def conflict(self, batch_id, source, entity, obj_id, field, old, proposed):
        self.session.execute(
            pg_insert(import_conflicts)
            .values(
                batch_id=batch_id,
                source=source,
                entity=entity,
                entity_id=obj_id,
                field=field,
                current_value=old.isoformat() if isinstance(old, date) else old,
                proposed_value=proposed.isoformat() if isinstance(proposed, date) else proposed,
            )
            .on_conflict_do_nothing()
        )

    def protected_fields(self, entity, obj_id):
        return set(
            self.session.scalars(
                select(manual_fields.c.field).where(
                    manual_fields.c.entity == entity, manual_fields.c.entity_id == obj_id
                )
            )
        )

    def create_catalog_row(self, source, entity, key, values, batch_id):
        table = IMPORT_TABLES[entity]
        obj_id = self.session.scalar(insert(table).values(**values).returning(table.c.id))
        self.session.execute(
            insert(import_keys).values(
                source=source,
                entity=entity,
                external_key=key,
                entity_id=obj_id,
                batch_id=batch_id,
            )
        )
        return obj_id

    def lock_catalog_row(self, entity, obj_id):
        table = IMPORT_TABLES[entity]
        fields = [table.c[col] for col in CATALOG[entity]]
        query = select(*fields).where(table.c.id == obj_id).with_for_update()
        return self.session.execute(query).mappings().one()

    def update_catalog_row(self, entity, obj_id, changes):
        table = IMPORT_TABLES[entity]
        self.session.execute(update(table).where(table.c.id == obj_id).values(**changes))

    def set_full_points(self, session_id, value, actor):
        self.session.execute(select(func.set_session_full_points(session_id, value, actor)))

    def entry_id(self, season_id, constructor_id):
        columns = entries.c
        obj_id = self.session.scalar(
            pg_insert(entries)
            .values(season_id=season_id, constructor_id=constructor_id)
            .on_conflict_do_nothing(index_elements=[columns.season_id, columns.constructor_id])
            .returning(columns.id)
        )
        if obj_id is None:
            obj_id = self.session.scalars(
                select(columns.id).where(
                    columns.season_id == season_id, columns.constructor_id == constructor_id
                )
            ).one()
        return obj_id

    def lock_session(self, session_id):
        return self.session.scalars(
            select(sessions.c.state).where(sessions.c.id == session_id).with_for_update()
        ).one()

    def current_results(self, entity, session_id):
        results = IMPORT_TABLES[entity]
        p = participations.c
        fields = [results.c[name] for name in RESULTS[entity]]
        query = (
            select(p.id, p.driver_id, p.entry_id, *fields)
            .select_from(participations.outerjoin(results, results.c.participation_id == p.id))
            .where(p.session_id == session_id)
        )
        return {row.driver_id: row for row in self.session.execute(query).mappings()}

    def apply_results(self, session_id, changes, actor):
        self.session.execute(select(func.import_protocol_results(session_id, literal(changes, JSONB), actor)))

    def publish_archive(self, session_id, actor):
        self.session.execute(select(func.publish_archive(session_id, actor)))

    def rule_for_year(self, year):
        return self.session.scalar(select(func.rule_for_year(year)))

    def record_omission(self, round_id, kind, source, reason, batch_id):
        statement = pg_insert(archive_omissions).values(
            round_id=round_id,
            kind=kind,
            source=source,
            reason=reason,
            batch_id=batch_id,
        )
        columns = archive_omissions.c
        self.session.execute(
            statement.on_conflict_do_update(
                index_elements=[columns.round_id, columns.kind, columns.source],
                set_={"reason": statement.excluded.reason, "batch_id": statement.excluded.batch_id},
                where=columns.reason.is_distinct_from(statement.excluded.reason),
            )
        )

    def clear_omission(self, round_id, kind, source):
        columns = archive_omissions.c
        self.session.execute(
            delete(archive_omissions).where(
                columns.round_id == round_id,
                columns.kind == kind,
                columns.source == source,
            )
        )
