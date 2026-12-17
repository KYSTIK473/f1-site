from ..columns import CATALOG
from ..package import Package
from .repository import LoadPackageRepository


class Loader:
    def __init__(self, repository: LoadPackageRepository, pkg: Package, batch_id: int):
        self.repository, self.pkg, self.batch_id = repository, pkg, batch_id
        self.ids = {}
        self.entries = {}
        self.conflicts = 0
        self.processed = sum(len(getattr(pkg, table)) for table in CATALOG)
        self.actor = f"import/{pkg.source}/{batch_id}"

    def conflict(self, table, obj_id, col, old, proposed):
        self.repository.conflict(self.batch_id, self.pkg.source, table, obj_id, col, old, proposed)
        self.conflicts += 1

    def patch(self, table, obj_id, old, proposed):
        changed = {col: val for col, val in proposed.items() if val is not None and val != old[col]}
        status = changed.get("status")
        if (
            table == "race_results"
            and status in {"unclassified", "dns", "dnf", "dsq"}
            and "position" not in proposed
        ):
            # An explicit non-classification establishes the absence of a finish position.
            if old["position"] is not None:
                changed["position"] = None
            if status in {"dns", "dsq"} and old["fastest_lap"] is True and "fastest_lap" not in proposed:
                changed["fastest_lap"] = False
        if not changed:
            return changed
        manual = self.repository.protected_fields(table, obj_id)
        protected = manual.intersection(changed)
        if (
            table == "race_results"
            and status
            and protected.intersection({"position", "status", "fastest_lap"})
        ):
            # Keep a coherent classification until the administrator reviews the changed status.
            protected.update(set(changed).intersection({"position", "status", "fastest_lap"}))
        for col in protected:
            value = changed.pop(col)
            if value is not None or col != "position" or not status:
                self.conflict(table, obj_id, col, old[col], value)
        return changed

    def catalog(self, table, key, values):
        obj_id = self.ids.get((table, key))
        if obj_id is None:
            obj_id = self.repository.create_catalog_row(self.pkg.source, table, key, values, self.batch_id)
            self.ids[table, key] = obj_id
        else:
            current = self.repository.lock_catalog_row(table, obj_id)
            changed = self.patch(table, obj_id, current, values)
            if table == "sessions" and "full_points" in changed:
                self.repository.set_full_points(obj_id, changed.pop("full_points"), self.actor)
            if changed:
                self.repository.update_catalog_row(table, obj_id, changed)
        return obj_id

    def entry(self, season_id, constructor_id):
        key = (season_id, constructor_id)
        if key not in self.entries:
            self.entries[key] = self.repository.entry_id(season_id, constructor_id)
        return self.entries[key]

    def protocol(self, session, session_id, season_id):
        # Both manual and provider writes serialize on this parent row.
        state = self.repository.lock_session(session_id)
        table = "qualifying_results" if session.kind == "qualifying" else "race_results"
        current = self.repository.current_results(table, session_id)
        changes = []
        conflicts_before = self.conflicts
        for result in session.results:
            driver = self.ids["drivers", result.driver]
            entry = self.entry(season_id, self.ids["constructors", result.constructor])
            row = current.get(driver)
            values = result.model_dump(exclude_none=True, exclude={"driver", "constructor"})
            if row:
                values = self.patch(table, row.id, row, values)
                entry_patch = self.patch("participations", row.id, row, {"entry_id": entry})
                if not entry_patch:
                    entry = row.entry_id
                if not values and entry == row.entry_id:
                    continue
            changes.append({"driver": driver, "entry": entry, "patch": values})
        if changes and self.conflicts > conflicts_before:
            # A protected place may still be occupied when the source promotes somebody else.
            # Defer interdependent moves. Independent timing/grid fields remain applicable.
            positions = {driver: row.position for driver, row in current.items()}
            for change in changes:
                if "position" in change["patch"]:
                    positions[change["driver"]] = change["patch"]["position"]
            known = [p for p in positions.values() if p is not None]
            if len(known) != len(set(known)):
                for change in changes:
                    row = current.get(change["driver"])
                    if row is None:
                        raise ValueError(
                            "New participation collides with a manually protected classification"
                        )
                    for field in ("position", "status"):
                        if field in change["patch"]:
                            self.conflict(table, row.id, field, row[field], change["patch"].pop(field))
                changes = [c for c in changes if c["patch"] or c["entry"] != current[c["driver"]].entry_id]
        if changes:
            self.repository.apply_results(session_id, changes, self.actor)
        if session.publish and state == "draft":
            self.repository.publish_archive(session_id, self.actor)
        self.processed += len(session.results)

    def apply(self):
        self.ids = self.repository.begin_import(self.pkg.source)
        for table in ("drivers", "constructors", "circuits"):
            for row in getattr(self.pkg, table):
                self.catalog(table, row.key, row.model_dump(exclude={"key", "predecessor"}))
        # Resolve ancestry only after both records have stable internal identifiers.
        for team in self.pkg.constructors:
            if team.predecessor:
                self.catalog(
                    "constructors", team.key, {"predecessor_id": self.ids["constructors", team.predecessor]}
                )
        for season in self.pkg.seasons:
            rule = self.repository.rule_for_year(season.year)
            self.catalog("seasons", season.key, {"name": season.name, "year": season.year, "rule_id": rule})
        round_seasons = {}
        for rnd in self.pkg.rounds:
            season = self.ids["seasons", rnd.season]
            self.catalog(
                "rounds",
                rnd.key,
                {
                    "name": rnd.name,
                    "number": rnd.number,
                    "race_date": rnd.race_date,
                    "season_id": season,
                    "circuit_id": self.ids["circuits", rnd.circuit],
                },
            )
            round_seasons[rnd.key] = season
        for note in self.pkg.omissions:
            self.repository.record_omission(
                self.ids["rounds", note.round],
                note.kind,
                self.pkg.source,
                note.reason,
                self.batch_id,
            )
        for session in self.pkg.sessions:
            round_id = self.ids["rounds", session.round]
            session_id = self.catalog(
                "sessions",
                session.key,
                {"round_id": round_id, "kind": session.kind, "full_points": session.full_points},
            )
            self.protocol(session, session_id, round_seasons[session.round])
            self.repository.clear_omission(round_id, session.kind, self.pkg.source)
