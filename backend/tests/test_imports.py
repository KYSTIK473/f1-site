import json

import pytest
from sqlalchemy import text

from app.errors import Conflict
from app.modules.imports.package import data_directory, read_package

from .import_support import load_file, resolve


def store(path, pkg):
    path.write_text(json.dumps(pkg, ensure_ascii=False), "utf-8")
    return path


def fixture_package():
    return json.loads((data_directory() / "demo.json").read_text("utf-8"))


def test_pit_lane_is_not_a_numbered_start(db, client, tmp_path):
    pkg = fixture_package()
    sessions = {s["key"]: s for s in pkg["sessions"]}
    qualifying = sessions["north/qualifying"]["results"]
    next(r for r in qualifying if r["driver"] == "iris")["position"] = 19
    race = {r["driver"]: r for r in sessions["north/race"]["results"]}
    race["iris"]["grid"] = 0
    race["luca"]["grid"] = None
    assert load_file(db.connection(), store(tmp_path / "grid.json", pkg))["state"] == "done"

    season = client.get("/api/seasons?q=2099").json()["items"][0]["id"]
    rows = client.get("/api/reports/grid", params={"season_id": season}).json()["items"]
    assert [r["grid"] for r in rows] == [1, 4, 0, None]
    assert [(r["qualified"], r["gained"]) for r in rows] == [(1, 0), (3, -1), (19, None), (4, None)]
    gains = client.get("/api/reports/gains", params={"season_id": season}).json()["items"]
    assert [(r["driver_name"], r["gained"]) for r in gains] == [("Noor Malik", 1)]


def test_import_repeat_field_protection_resolution_and_omissions(db, tmp_path):
    connection = db.connection()
    pkg = fixture_package()
    path = store(tmp_path / "test.json", pkg)
    first = load_file(connection, path)
    assert (first["state"], first["conflicts"], first["error"]) == ("done", 0, None)
    audit_count = db.scalar(text("SELECT count(*) FROM audit_log"))
    assert load_file(connection, path)["conflicts"] == 0
    assert db.scalar(text("SELECT count(*) FROM audit_log")) == audit_count
    key = db.scalar(text("SELECT id FROM drivers WHERE name='Iris Vale'"))
    db.execute(text("UPDATE drivers SET nationality='Finnish' WHERE id=:id"), {"id": key})
    pkg["drivers"][0]["name"] = "Iris V."
    pkg["drivers"][1].pop("nationality")
    store(path, pkg)
    for _ in range(2):
        assert load_file(connection, path)["conflicts"] == 1
    assert db.execute(text("SELECT name,nationality FROM drivers WHERE id=:id"), {"id": key}).one() == (
        "Iris V.",
        "Finnish",
    )
    assert db.scalar(text("SELECT nationality FROM drivers WHERE name='Leon Hart'")) == "German"
    c = db.execute(text("SELECT * FROM import_conflicts WHERE state='open'")).mappings().one()
    assert (c["field"], c["current_value"], c["proposed_value"]) == ("nationality", "Finnish", "British")
    assert resolve(db, c["id"], "keep", "race director")["state"] == "kept"
    connection = db.connection()
    assert load_file(connection, path)["state"] == "done"
    assert db.scalar(text("SELECT count(*) FROM import_conflicts")) == 1
    pkg["drivers"][0]["nationality"] = "Italian"
    assert load_file(connection, store(path, pkg))["conflicts"] == 1
    new_id = db.scalar(text("SELECT id FROM import_conflicts WHERE state='open'"))
    assert resolve(db, new_id, "accept", "race director")["state"] == "accepted"
    assert db.scalar(text("SELECT nationality FROM drivers WHERE id=:id"), {"id": key}) == "Italian"
    assert load_file(db.connection(), path)["conflicts"] == 0
    with pytest.raises(Conflict, match="Расхождение уже обработано"):
        resolve(db, new_id, "keep", "race director")


def test_protocol_field_conflict_and_stale_resolution(db, tmp_path):
    pkg = fixture_package()
    path = store(tmp_path / "protocol.json", pkg)
    assert load_file(db.connection(), path)["state"] == "done"
    row = (
        db.execute(
            text("""
        SELECT v.* FROM v_driver_history v WHERE v.year=2099 AND kind='race' AND position=1
    """)
        )
        .mappings()
        .one()
    )
    db.execute(
        text("SELECT correct_result(:s,:p,CAST(:patch AS jsonb),'admin')"),
        {"s": row["session_id"], "p": row["participation_id"], "patch": '{"grid":4}'},
    )
    assert load_file(db.connection(), path)["conflicts"] == 1
    cid = db.scalar(text("SELECT id FROM import_conflicts WHERE field='grid'"))
    db.execute(
        text("SELECT correct_result(:s,:p,CAST(:patch AS jsonb),'admin')"),
        {"s": row["session_id"], "p": row["participation_id"], "patch": '{"grid":3}'},
    )
    with pytest.raises(Conflict, match="изменился после регистрации расхождения"):
        resolve(db, cid, "accept", "admin")
    assert (
        db.scalar(
            text("SELECT grid FROM race_results WHERE participation_id=:id"), {"id": row["participation_id"]}
        )
        == 3
    )


def test_validation_and_partial_database_failure_are_logged(db, tmp_path):
    pkg = fixture_package()
    pkg["sessions"][-1]["results"][0]["driver"] = "missing"
    path = store(tmp_path / "bad.json", pkg)
    result = load_file(db.connection(), path)
    assert result["state"] == "failed" and "Unknown driver" in result["error"]
    assert db.scalar(text("SELECT count(*) FROM seasons WHERE year=2099")) == 0
    pkg = fixture_package()
    pkg["sessions"][-1]["results"][0]["status"] = "dns"  # cannot have a finishing position
    failed = load_file(db.connection(), store(path, pkg))
    assert failed["state"] == "failed"
    assert db.scalar(text("SELECT count(*) FROM seasons WHERE year=2099")) == 0
    assert db.scalar(text("SELECT count(*) FROM import_keys WHERE source='f1-demo'")) == 0


def test_refresh_failure_preserves_import_and_records_retry(db):
    # Fail the timestamp update after the materialized view was refreshed.
    db.execute(text("ALTER TABLE report_refresh ADD CONSTRAINT block_refresh CHECK (false) NOT VALID"))
    refreshed_at = db.scalar(text("SELECT refreshed_at FROM report_refresh WHERE name='driver_career'"))
    batch = load_file(db.connection(), data_directory() / "demo.json")

    assert batch["state"] == "done"
    assert "повторное обновление" in batch["error"]
    assert db.scalar(text("SELECT count(*) FROM seasons WHERE year=2099")) == 1
    assert db.scalar(text("SELECT refreshed_at FROM report_refresh WHERE name='driver_career'")) == refreshed_at


def test_offline_archive_coverage_and_known_finishes():
    small = read_package(data_directory() / "archive-sample.json.gz")
    assert sum(len(s.results) for s in small.sessions) == 2119
    starts = {s.key: s for s in small.sessions}
    monaco = starts["2/race"]
    assert monaco.results[0].driver == "juan-manuel-fangio"
    assert monaco.results[0].position == 1 and monaco.results[0].fastest_lap
    assert starts["1/qualifying"].results[0].q1_ms is None
    archive = read_package(data_directory() / "archive.json.gz")
    assert [s.year for s in archive.seasons] == list(range(1950, 2025))
    assert sum(len(s.results) for s in archive.sessions) == 50454
    assert len(archive.omissions) == 63
    assert next(c.predecessor for c in archive.constructors if c.key == "mercedes") == "brawn"
    assert any(n.round == "1" and n.kind == "race" for n in small.omissions)


def test_team_lineage_resolves_forward_reference_and_preserves_manual_correction(db, tmp_path):
    pkg = fixture_package()
    pkg["constructors"][0]["predecessor"] = "apex"
    path = store(tmp_path / "lineage.json", pkg)
    for _ in range(2):
        loaded = load_file(db.connection(), path)
        assert (loaded["state"], loaded["conflicts"], loaded["processed"]) == ("done", 0, 32)
    actual = db.execute(
        text("""
        SELECT t.id, p.name FROM constructors t JOIN constructors p ON p.id=t.predecessor_id
        WHERE t.name='Nova Racing'
    """)
    ).one()
    assert actual.name == "Apex Motorsport"
    db.execute(text("UPDATE constructors SET predecessor_id=NULL WHERE id=:id"), {"id": actual.id})
    assert load_file(db.connection(), path)["conflicts"] == 1
    assert db.scalar(text("SELECT predecessor_id FROM constructors WHERE id=:id"), {"id": actual.id}) is None
    cid = db.scalar(
        text("SELECT id FROM import_conflicts WHERE field='predecessor_id' AND entity_id=:id"),
        {"id": actual.id},
    )
    assert resolve(db, cid, "accept", "director")["state"] == "accepted"
    assert load_file(db.connection(), path)["conflicts"] == 0


def test_archive_sample_public_profiles_and_gap(db, client):
    batch = load_file(db.connection(), data_directory() / "archive-sample.json.gz")
    assert (batch["state"], batch["error"]) == ("done", None)
    rid = db.scalar(text("SELECT entity_id FROM import_keys WHERE entity='rounds' AND external_key='1'"))
    card = client.get(f"/api/rounds/{rid}").json()
    assert any(gap["kind"] == "race" and "совместное" in gap["reason"] for gap in card["omissions"])
    checks = {(2013, "Kimi Räikkönen"): (25, 25), (2024, "Max Verstappen"): (26, 25)}
    for (year, driver), expected in checks.items():
        row = db.execute(
            text("""
            SELECT historical_points,modern_points FROM v_driver_history
            WHERE year=:y AND round_number=1 AND kind='race' AND driver_name=:d
        """),
            {"y": year, "d": driver},
        ).one()
        assert tuple(row) == expected


def test_source_disqualification_preserves_manual_place_until_decision(db, tmp_path):
    pkg = fixture_package()
    path = store(tmp_path / "decision.json", pkg)
    assert load_file(db.connection(), path)["state"] == "done"
    race = (
        db.execute(
            text("""
        SELECT session_id,participation_id FROM v_driver_history
        WHERE round_number=1 AND kind='race' AND year=2099 AND position=1
    """)
        )
        .mappings()
        .one()
    )
    db.execute(
        text("SELECT correct_result(:session_id,:participation_id,CAST(:patch AS jsonb),'admin')"),
        {**race, "patch": '{"position":2}'},
    )
    rows = next(s["results"] for s in pkg["sessions"] if s["key"] == "north/race")
    rows[0].update(status="dsq", fastest_lap=False, position=None)
    rows[1]["position"], rows[2]["position"] = 1, 2
    result = load_file(db.connection(), store(path, pkg))
    assert result["state"] == "done" and result["conflicts"] > 0
    assert (
        db.scalar(text("SELECT position FROM race_results WHERE participation_id=:participation_id"), race)
        == 2
    )
    cid = db.scalar(
        text("SELECT id FROM import_conflicts WHERE entity_id=:participation_id AND field='status'"), race
    )
    assert resolve(db, cid, "accept", "race director")["state"] == "accepted"
    assert db.execute(
        text("SELECT position,status FROM race_results WHERE participation_id=:participation_id"), race
    ).one() == (None, "dsq")


def test_import_waits_for_admin_field_change_with_deployment_roles(db_engine, tmp_path):
    import time
    from concurrent.futures import ThreadPoolExecutor
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session

    with db_engine.connect() as conn:
        groups = set(
            conn.scalars(text("SELECT rolname FROM pg_roles WHERE rolname IN ('f1_import','f1_app')"))
        )
        if len(groups) < 2:
            pytest.skip("The database bootstrap creates deployment roles f1_import and f1_app")
    role_engine = create_engine(
        db_engine.url,
        connect_args={"options": "-c role=f1_import", "application_name": "f1-import-concurrency-test"},
    )
    pkg = {k: [] for k in ("drivers", "constructors", "circuits", "seasons", "rounds", "sessions")}
    pkg.update(
        version=1,
        source="concurrency-test",
        drivers=[{"key": "test-driver", "name": "Concurrent driver", "nationality": "Italian"}],
    )
    path = store(tmp_path / "concurrent.json", pkg)
    try:
        assert load_file(role_engine, path)["state"] == "done"
        with ThreadPoolExecutor(1) as pool, db_engine.connect() as admin:
            with admin.begin():
                pid = admin.scalar(text("SELECT pg_backend_pid()"))
                admin.execute(text("SET LOCAL ROLE f1_app"))
                admin.execute(text("UPDATE drivers SET nationality='Finnish' WHERE name='Concurrent driver'"))
                waiting = pool.submit(load_file, role_engine, path)
                deadline = time.monotonic() + 5
                while not admin.scalar(
                    text("""
                    SELECT EXISTS (SELECT FROM pg_stat_activity
                      WHERE application_name='f1-import-concurrency-test' AND :pid=ANY(pg_blocking_pids(pid)))
                """),
                    {"pid": pid},
                ):
                    assert time.monotonic() < deadline
                    time.sleep(0.01)
            assert waiting.result(timeout=10)["conflicts"] == 1
        with Session(role_engine) as resolve_db:
            cid = resolve_db.scalar(text("SELECT id FROM import_conflicts WHERE source='concurrency-test'"))
            assert resolve(resolve_db, cid, "accept", "admin")["state"] == "accepted"
            assert (
                resolve_db.scalar(text("SELECT nationality FROM drivers WHERE name='Concurrent driver'"))
                == "Italian"
            )
    finally:
        role_engine.dispose()


def test_recent_archive_standings_calendar_and_shared_circuit(db, client):
    data = data_directory()
    assert load_file(db.connection(), data / "archive-sample.json.gz")["state"] == "done"
    circuit_id = db.scalar(
        text("SELECT entity_id FROM import_keys WHERE entity='circuits' AND external_key='losail'")
    )
    batch = load_file(db.connection(), data / "recent.json.gz")
    assert (batch["state"], batch["error"], batch["conflicts"]) == ("done", None, 0)
    for year, driver, points, team, team_points in (
        (2025, "Lando Norris", 423, "McLaren", 833),
        (2026, "Kimi Antonelli", 402, "Mercedes", 666),
    ):
        season = db.scalar(text("SELECT id FROM seasons WHERE year=:year"), {"year": year})
        for group, name, score in (("drivers", driver, points), ("constructors", team, team_points)):
            resp = client.get("/api/standings", params={"season_id": season, "group": group})
            assert resp.status_code == 200
            leader = resp.json()["items"][0]
            assert (leader["name"], leader["points"], leader["rank"], leader["incomplete"]) == (
                name,
                score,
                1,
                False,
            )
    rounds = client.get("/api/rounds", params={"season_id": season, "sort": "number"}).json()["items"]
    assert len(rounds) == 23
    assert [(r["number"], r["race_date"]) for r in rounds[-3:]] == [
        (21, "2026-11-22"),
        (22, "2026-11-29"),
        (23, "2026-12-06"),
    ]
    assert rounds[-2]["circuit_id"] == circuit_id
    for planned in rounds[-2:]:
        assert client.get(f"/api/rounds/{planned['id']}").json()["sessions"] == []
    last = db.execute(
        text("""
        SELECT driver_name,status,position,historical_points FROM v_driver_history
        WHERE year=2026 AND kind='race' AND round_number=21
          AND driver_name IN ('Max Verstappen','Fernando Alonso','Alexander Albon')
        ORDER BY position NULLS LAST
    """)
    ).all()
    assert last == [
        ("Max Verstappen", "finished", 1, 25),
        ("Fernando Alonso", "classified", 19, 0),
        ("Alexander Albon", "dns", None, 0),
    ]
    assert load_file(db.connection(), data / "recent.json.gz")["conflicts"] == 0


def test_date_conflict_uses_iso_values_and_checks_current_date(db, tmp_path):
    pkg = fixture_package()
    pkg["rounds"][0]["race_date"] = "2099-03-08"
    path = store(tmp_path / "dates.json", pkg)
    assert load_file(db.connection(), path)["state"] == "done"
    db.execute(text("UPDATE rounds SET race_date=DATE '2099-03-09' WHERE name='North Harbour Grand Prix'"))
    batch = load_file(db.connection(), path)
    assert (batch["state"], batch["conflicts"]) == ("done", 1)
    row = db.execute(
        text("SELECT id,current_value,proposed_value FROM import_conflicts WHERE field='race_date'")
    ).one()
    assert (row.current_value, row.proposed_value) == ("2099-03-09", "2099-03-08")
    assert resolve(db, row.id, "accept", "director")["state"] == "accepted"
    assert (
        db.scalar(text("SELECT race_date FROM rounds WHERE name='North Harbour Grand Prix'")).isoformat()
        == "2099-03-08"
    )
