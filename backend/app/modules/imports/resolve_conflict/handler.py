from app.errors import Conflict, InvalidInput, NotFound

from ..columns import CATALOG, RESULTS
from .repository import ResolveConflictRepository


class ResolveConflictHandler:
    def __init__(self, repository: ResolveConflictRepository):
        self.repository = repository

    def __call__(self, conflict_id: int, decision: str, actor: str):
        conflict = self.repository.lock_conflict(conflict_id)
        if conflict is None:
            raise NotFound("Расхождение не найдено")
        if conflict["state"] != "open":
            raise Conflict("Расхождение уже обработано")
        if decision == "accept":
            self.accept(conflict, actor)
        return self.repository.mark_resolved(
            conflict_id, "accepted" if decision == "accept" else "kept", actor
        )

    def accept(self, conflict, actor):
        entity, field, obj_id = conflict["entity"], conflict["field"], conflict["entity_id"]
        allowed = CATALOG | RESULTS | {"participations": ("entry_id",)}
        if field not in allowed.get(entity, ()):
            raise InvalidInput("Поле недоступно для импорта")
        value = conflict["proposed_value"]
        if entity in CATALOG:
            current = self.repository.catalog_value_for_update(entity, field, obj_id)
            if current is None or current[0] != conflict["current_value"]:
                raise Conflict("Запись изменилась после регистрации расхождения")
            self.repository.set_catalog_value(entity, field, obj_id, value, actor)
        else:
            target = self.repository.lock_result_session(obj_id)
            if target is None:
                raise Conflict("Участие удалено")
            if self.repository.result_value(entity, field, obj_id) != conflict["current_value"]:
                raise Conflict("Результат изменился после регистрации расхождения")
            self.accept_result(entity, field, obj_id, value, target, actor)
        self.repository.release_manual_field(entity, obj_id, field)

    def accept_result(self, entity, field, obj_id, value, target, actor):
        session_id = target.session_id
        if entity == "participations":
            self.repository.change_entry_or_draft_result(session_id, target.driver_id, value, {}, actor)
            return
        patch = {field: value}
        if field == "status" and value in ("unclassified", "dsq", "dns", "dnf"):
            patch["position"] = None
            if value in ("dsq", "dns"):
                patch["fastest_lap"] = False
        if target.state != "published":
            self.repository.change_entry_or_draft_result(
                session_id, target.driver_id, target.entry_id, patch, actor
            )
        elif field == "status" and value == "dsq":
            self.repository.disqualify(session_id, obj_id, actor)
        else:
            self.repository.correct(session_id, obj_id, patch, actor)
