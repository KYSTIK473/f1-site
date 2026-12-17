import json
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text
from sqlalchemy.exc import DBAPIError

from app.modules.standings.get_standings.query import standings_query


def value(db, sql, **parameters):
    return db.execute(text(sql), parameters).scalar_one()


def championship(db, year=2087, rule=2022):
    season = value(db, """INSERT INTO seasons(year,name,rule_id)
                   VALUES (:year,'Scoring controls',rule_for_year(:rule)) RETURNING id""", year=year, rule=rule)
    circuit = value(db, "INSERT INTO circuits(name) VALUES ('Control circuit') RETURNING id")
    rnd = value(db, """INSERT INTO rounds(season_id,circuit_id,number,name)
                VALUES (:s,:c,1,'Control GP') RETURNING id""", s=season, c=circuit)
    session = value(db, "INSERT INTO sessions(round_id,kind) VALUES (:r,'race') RETURNING id", r=rnd)
    team = value(db, "INSERT INTO constructors(name) VALUES ('Control team') RETURNING id")
    entry = value(db, "INSERT INTO entries(season_id,constructor_id) VALUES (:s,:t) RETURNING id", s=season, t=team)
    return season, rnd, session, entry


def add_driver(db, session, entry, name, **detail):
    driver = value(db, "INSERT INTO drivers(name) VALUES (:name) RETURNING id", name=name)
    return value(db, "SELECT put_result(:s,:d,:e,CAST(:detail AS jsonb),'steward')",
                 s=session, d=driver, e=entry, detail=json.dumps(detail))


def failure(db, state, sql, **parameters):
    with pytest.raises(DBAPIError) as caught:
        with db.begin_nested():
            db.execute(text(sql), parameters)
    assert caught.value.orig.sqlstate == state


def points(db, session):
    return [tuple(r) for r in db.execute(text("""
        SELECT position,historical_points,modern_points FROM v_protocol
        WHERE session_id=:s ORDER BY position NULLS LAST,participation_id
    """), {"s": session})]


def test_publish_correct_and_disqualify_atomically(db):
    _, _, session, entry = championship(db)
    first = add_driver(db, session, entry, "First", position=1, status="finished", fastest_lap=False)
    second = add_driver(db, session, entry, "Second", position=2, status="finished", fastest_lap=True)
    add_driver(db, session, entry, "Third", position=3, status="finished", fastest_lap=False)
    assert points(db, session) == []
    value(db, "SELECT publish_session(:s,'chief')", s=session)
    assert points(db, session) == [(1,25,25), (2,19,18), (3,15,15)]

    # The move adjusts two *other* rows before the invalid status is checked.
    before_audit = value(db, "SELECT count(*) FROM audit_log")
    failure(db, "23514", "SELECT correct_result(:s,:p,CAST(:patch AS jsonb),'chief')",
            s=session, p=first, patch=json.dumps({"position": 3, "status": "dns"}))
    assert value(db, "SELECT count(*) FROM audit_log") == before_audit
    assert points(db, session) == [(1,25,25), (2,19,18), (3,15,15)]

    value(db, "SELECT correct_result(:s,:p,CAST(:patch AS jsonb),'chief')",
          s=session, p=first, patch=json.dumps({"position": 3}))
    assert points(db, session) == [(1,26,25), (2,18,18), (3,15,15)]
    value(db, "SELECT disqualify_result(:s,:p,'chief')", s=session, p=second)
    assert points(db, session) == [(1,None,25), (2,None,18), (None,0,0)]
    value(db, "SELECT correct_result(:s,:p,CAST(:patch AS jsonb),'chief')",
          s=session, p=first, patch=json.dumps({"fastest_lap": True}))
    assert points(db, session) == [(1,25,25), (2,19,18), (None,0,0)]
    assert value(db, """SELECT count(*) FROM audit_log WHERE entity='sessions'
                 AND entity_id=:s AND operation='publish' AND actor='chief'
                 AND (before_data->>'state',after_data->>'state')=('draft','published')""", s=session) == 1
    assert value(db, """SELECT count(*) FROM audit_log WHERE entity='race_results'
                 AND entity_id=:p AND operation='disqualify' AND after_data->>'status'='dsq'""", p=second) == 1
    failure(db, "55000", "SELECT disqualify_result(:s,:p,'chief')", s=session, p=second)


def test_unsupported_or_unknown_facts_and_archive_refresh(db):
    _, _, session, entry = championship(db, rule=1950)
    winner = add_driver(db, session, entry, "Archive winner", position=1, status="finished")
    add_driver(db, session, entry, "Unknown")
    failure(db, "23514", "SELECT publish_session(:s,'chief')", s=session)
    assert value(db, "SELECT state FROM sessions WHERE id=:s", s=session) == "draft"
    value(db, "SELECT publish_archive(:s,'archive')", s=session)
    assert points(db, session) == [(1,None,25), (None,None,None)]
    value(db, "SELECT refresh_driver_career()")
    assert tuple(db.execute(text("""SELECT starts,wins,podiums FROM driver_career
                         WHERE driver_id=(SELECT driver_id FROM participations WHERE id=:p)"""),
                            {"p": winner}).one()) == (1,1,1)


def test_incomplete_managed_protocol_and_invariants(db):
    season, rnd, session, entry = championship(db)
    failure(db, "23514", "SELECT publish_session(:s,'chief')", s=session)
    first = add_driver(db, session, entry, "No fact", position=1, status="finished")
    failure(db, "23514", "SELECT publish_session(:s,'chief')", s=session)
    second = add_driver(db, session, entry, "Duplicate", position=1, status="finished", fastest_lap=True)
    failure(db, "23514", "SELECT publish_session(:s,'chief')", s=session)
    value(db, "SELECT remove_result(:s,:p,'chief')", s=session, p=second)
    driver = value(db, "SELECT driver_id FROM participations WHERE id=:p", p=first)
    _, _, _, wrong_entry = championship(db, year=2088)
    failure(db, "23514", "SELECT put_result(:s,:d,:e,'{}','chief')", s=session, d=driver, e=wrong_entry)
    failure(db, "23514", "INSERT INTO qualifying_results(participation_id) VALUES (:p)", p=first)
    failure(db, "22023", "SELECT put_result(:s,:d,:e,CAST(:patch AS jsonb),'chief')",
            s=session, d=driver, e=entry, patch=json.dumps({"q2_ms": 1}))
    value(db, "SELECT put_result(:s,:d,:e,CAST(:patch AS jsonb),'chief')",
          s=session, d=driver, e=entry, patch=json.dumps({"fastest_lap": False}))
    value(db, "SELECT publish_session(:s,'chief')", s=session)
    failure(db, "55000", "UPDATE race_results SET position=NULL WHERE participation_id=:p", p=first)
    failure(db, "55000", "UPDATE sessions SET full_points=false WHERE id=:s", s=session)
    failure(db, "55000", "DELETE FROM sessions WHERE id=:s", s=session)
    failure(db, "55000", "UPDATE seasons SET rule_id=rule_for_year(2025) WHERE id=:s", s=season)
    failure(db, "55000", "UPDATE rounds SET season_id=(SELECT season_id FROM entries WHERE id=:e) WHERE id=:r",
            r=rnd,e=wrong_entry)


@pytest.mark.parametrize(("rule","kind","expected"), [(2009,"race",10), (2018,"race",25),
                        (2021,"sprint",3), (2024,"sprint",8), (2025,"race",25)])
def test_version_scales(db, rule, kind, expected):
    _, _, session, entry = championship(db, rule=rule)
    db.execute(text("UPDATE sessions SET kind=:kind WHERE id=:s"), {"s":session,"kind":kind})
    add_driver(db, session, entry, "Winner", position=1, status="finished", fastest_lap=True)
    value(db, "SELECT publish_session(:s,'official')", s=session)
    assert points(db,session) == [(1,expected,8 if kind=="sprint" else 25)]


def test_explicit_role_boundary(db):
    if not value(db, "SELECT EXISTS(SELECT FROM pg_roles WHERE rolname='f1_app')"):
        pytest.skip("Group role f1_app is provisioned by the deployment bootstrap")
    _, _, session, entry = championship(db)
    first = add_driver(db, session, entry, "A", position=1, status="finished", fastest_lap=True)
    db.execute(text("SET LOCAL ROLE f1_app"))
    value(db, "SELECT publish_session(:s,'web-admin')", s=session)
    failure(db, "42501", "UPDATE race_results SET grid=3 WHERE participation_id=:p", p=first)
    failure(db, "42501", "SELECT publish_archive(:s,'web-admin')", s=session)
    failure(db, "42501", "SELECT recalculate_session(:s)", s=session)
    db.execute(text("SELECT set_config('f1.operation','correct',true)"))
    failure(db, "55000", "UPDATE sessions SET state='draft' WHERE id=:s", s=session)


@pytest.mark.parametrize("kind", ["race", "sprint"])
def test_confirmed_unclassified_participant(db, kind):
    season, rnd, sid, entry = championship(db, rule=2026)
    db.execute(text("UPDATE sessions SET kind=:kind WHERE id=:s"), {"s":sid, "kind":kind})
    nc = add_driver(db, sid, entry, "Unclassified starter", status="unclassified")
    unknown = add_driver(db, sid, entry, "Incomplete result")
    value(db, "SELECT publish_archive(:s,'source')", s=sid)
    assert points(db,sid) == [(None,0,0), (None,None,None)]
    value(db, "SELECT refresh_driver_career()")
    assert value(db, """SELECT starts FROM driver_career WHERE driver_id=(
                 SELECT driver_id FROM participations WHERE id=:id)""", id=nc) == (1 if kind=="race" else 0)
    failure(db, "23514", "SELECT correct_result(:s,:p,CAST(:patch AS jsonb),'chief')",
            s=sid, p=nc, patch=json.dumps({"position":1}))
    quali = value(db, "INSERT INTO sessions(round_id,kind) VALUES (:r,'qualifying') RETURNING id", r=rnd)
    driver = value(db, "SELECT driver_id FROM participations WHERE id=:p", p=nc)
    failure(db, "22023", "SELECT put_result(:s,:d,:e,CAST(:patch AS jsonb),'chief')",
            s=quali, d=driver, e=entry, patch=json.dumps({"status":"unclassified"}))
    rows = db.execute(standings_query(season, "drivers")).mappings().all()
    assert [(r["name"],r["points"],r["incomplete"]) for r in rows] == [
        ("Unclassified starter",0,False), ("Incomplete result",None,True)]
    value(db, "SELECT correct_result(:s,:p,CAST(:patch AS jsonb),'chief')",
          s=sid, p=unknown, patch=json.dumps({"status":"unclassified"}))
    assert value(db, """SELECT count(*) FROM audit_log WHERE entity='race_results' AND entity_id=:p
                 AND operation='correct' AND after_data->>'status'='unclassified'""", p=unknown) == 1
    teams = db.execute(standings_query(season, "constructors")).mappings().one()
    assert (teams["points"],teams["modern_points"],teams["incomplete"]) == (0,0,False)
    value(db, "SELECT set_session_full_points(:s,false,'chief')", s=sid)
    assert points(db,sid) == [(None,None,None), (None,None,None)]


def test_archive_distance_corrections_and_rule_version_change(db):
    _, _, sid, entry = championship(db, rule=2009)
    pid = add_driver(db, sid, entry, "Control winner", position=1, status="finished", fastest_lap=True)
    value(db, "SELECT publish_archive(:s,'archive')", s=sid)
    value(db, "SELECT set_session_full_points(:s,NULL,'steward')", s=sid)
    assert points(db,sid) == [(1,None,None)]
    value(db, "SELECT set_session_full_points(:s,true,'steward')", s=sid)
    assert points(db,sid) == [(1,10,25)]
    value(db, "SELECT activate_rule_set(rule_for_year(2019))")
    assert points(db,sid) == [(1,10,26)]
    value(db, "SELECT correct_result(:s,:p,CAST(:patch AS jsonb),'steward')",
          s=sid,p=pid,patch=json.dumps({"position": 2}))
    # The formerly active version remains attributable and consistent.
    assert value(db, """SELECT points FROM result_points WHERE participation_id=:p
                 AND rule_id=rule_for_year(2026)""",p=pid) == 18
    _, _, managed, entry = championship(db,year=2088)
    add_driver(db, managed, entry, "Managed winner", position=1, status="finished", fastest_lap=True)
    value(db, "SELECT publish_session(:s,'steward')",s=managed)
    failure(db, "23514", "SELECT set_session_full_points(:s,false,'steward')",s=managed)
    assert value(db,"SELECT full_points FROM sessions WHERE id=:s",s=managed)


def test_archive_batch_validates_final_classification(db):
    _, _, sid, entry = championship(db)
    a = add_driver(db,sid,entry,"A",position=1,status="finished",fastest_lap=True)
    b = add_driver(db,sid,entry,"B",position=2,status="finished",fastest_lap=False)
    value(db,"SELECT publish_archive(:s,'archive')",s=sid)
    da = value(db,"SELECT driver_id FROM participations WHERE id=:p",p=a)
    db_ = value(db,"SELECT driver_id FROM participations WHERE id=:p",p=b)
    rows = [{"driver":da,"entry":entry,"patch":{"position":2}},
            {"driver":db_,"entry":entry,"patch":{"position":1}}]
    failure(db,"23514","SELECT import_protocol_results(:s,CAST(:rows AS jsonb),'source')",
            s=sid,rows=json.dumps(rows[:1]))
    value(db,"SELECT import_protocol_results(:s,CAST(:rows AS jsonb),'source')",s=sid,rows=json.dumps(rows))
    assert points(db,sid) == [(1,25,25),(2,19,18)]


def test_constructor_lineage_preserves_history(db):
    first = value(db,"INSERT INTO constructors(name) VALUES ('First') RETURNING id")
    second = value(db,"INSERT INTO constructors(name,predecessor_id) VALUES ('Second',:f) RETURNING id",f=first)
    failure(db,"23514","UPDATE constructors SET predecessor_id=:s WHERE id=:f",s=second,f=first)
    failure(db,"23503","DELETE FROM constructors WHERE id=:f",f=first)


def test_two_connections_without_lock_repeat_effect(db_engine):
    # Compare the production function with the explicitly unguarded toy table
    # in the disposable test database. No production constraint is disabled.
    with db_engine.begin() as setup:
        setup.exec_driver_sql("CREATE TABLE unguarded_publication_demo (state text, effects integer)")
        setup.exec_driver_sql("INSERT INTO unguarded_publication_demo VALUES ('draft',0)")
    try:
        with db_engine.connect() as first, db_engine.connect() as second:
            assert value(first,"SELECT state FROM unguarded_publication_demo") == "draft"
            assert value(second,"SELECT state FROM unguarded_publication_demo") == "draft"
            update = "UPDATE unguarded_publication_demo SET state='published', effects=effects+1"
            first.exec_driver_sql(update)
            first.commit()
            second.exec_driver_sql(update)
            second.commit()
            assert value(second,"SELECT effects FROM unguarded_publication_demo") == 2
    finally:
        with db_engine.begin() as cleanup:
            cleanup.exec_driver_sql("DROP TABLE unguarded_publication_demo")


def test_two_connections_publish_once(db_engine):
    # Both callers have seen the draft before the first transaction commits.
    with db_engine.begin() as setup:
        next_year = value(setup, "SELECT greatest(coalesce(max(year),3788),3788)+1 FROM seasons")
        _, _, sid, entry = championship(setup, year=next_year)
        add_driver(setup, sid, entry, "Concurrent winner", position=1, status="finished", fastest_lap=True)
    second_pid = []
    attempt = Event()

    def competing_publish():
        with db_engine.connect() as other:
            assert value(other, "SELECT state FROM sessions WHERE id=:s", s=sid) == "draft"
            second_pid.append(value(other, "SELECT pg_backend_pid()"))
            attempt.set()
            with pytest.raises(DBAPIError) as caught:
                value(other, "SELECT publish_session(:s,'second')", s=sid)
            return caught.value.orig.sqlstate

    with ThreadPoolExecutor(max_workers=1) as worker, db_engine.connect() as first:
        with first.begin():
            first_pid = value(first, "SELECT pg_backend_pid()")
            value(first, "SELECT publish_session(:s,'first')", s=sid)
            waiting = worker.submit(competing_publish)
            assert attempt.wait(5)
            deadline = time.monotonic() + 5
            while first_pid not in value(first, "SELECT pg_blocking_pids(:pid)", pid=second_pid[0]):
                assert time.monotonic() < deadline, "The second connection did not wait on the session"
                time.sleep(0.01)
        assert waiting.result(timeout=5) == "55000"
        assert value(first,"""SELECT count(*) FROM audit_log WHERE entity='sessions'
                     AND entity_id=:s AND operation='publish'""", s=sid) == 1


def test_upgrade_populated_legacy_database(db_engine):
    # Dedicated disposable database, including an independent Alembic version table.
    database_name = "f1_legacy_test_" + uuid.uuid4().hex
    admin = db_engine.execution_options(isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        conn.exec_driver_sql(f'CREATE DATABASE "{database_name}"')
    legacy = create_engine(db_engine.url.set(database=database_name))
    try:
        config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
        with legacy.begin() as conn:
            config.attributes["connection"] = conn
            command.upgrade(config, "0001_legacy")
            conn.exec_driver_sql("""
                INSERT INTO seasons(id,year,name) VALUES (41,2009,'2009');
                INSERT INTO circuits(id,name) VALUES (42,'Track');
                INSERT INTO drivers(id,name) VALUES (43,'Archive driver');
                INSERT INTO constructors(id,name) VALUES (44,'Archive team');
                INSERT INTO rounds(id,season_id,circuit_id,number,name) VALUES (45,41,42,1,'GP');
                INSERT INTO entries(id,season_id,constructor_id) VALUES (46,41,44);
                INSERT INTO legacy_results(id,round_id,driver_id,entry_id,position,status)
                    VALUES (151,45,43,46,2,'finished')
            """)
            command.upgrade(config, "0003_championship")
            actual = conn.execute(text("""
                SELECT p.id,s.round_id,p.driver_id,p.entry_id,q.position,q.status,q.fastest_lap,s.state
                FROM participations p JOIN sessions s ON s.id=p.session_id
                JOIN race_results q ON q.participation_id=p.id
            """)).one()
            assert tuple(actual) == (151,45,43,46,2,"finished",None,"draft")
            assert value(conn, "SELECT nextval(pg_get_serial_sequence('participations','id'))") == 152
            command.upgrade(config, "0008_calendar")
            sid = value(conn,"SELECT id FROM sessions WHERE round_id=45")
            no_status = add_driver(conn, sid, 46, "Unrecorded status")
            value(conn,"SELECT publish_archive(:s,'archive')",s=sid)
            command.upgrade(config, "head")
            assert conn.execute(text("SELECT id,race_date FROM rounds WHERE id=45")).one() == (45,None)
            assert points(conn,sid) == [(2,8,18), (None,None,None)]
            assert value(conn,"SELECT status FROM race_results WHERE participation_id=:p",p=no_status) is None
            assert value(conn,"SELECT starts FROM driver_career WHERE driver_id=43") == 1
    finally:
        legacy.dispose()
        with admin.connect() as conn:
            conn.exec_driver_sql(f'DROP DATABASE "{database_name}"')


def test_report_places_and_starts(db, client):
    season, _, session, entry = championship(db, rule=2026)
    for position in (11, 12):
        add_driver(db, session, entry, f"Driver {position}", position=position, status="finished")
    add_driver(db, session, entry, "Retired", status="dnf")
    add_driver(db, session, entry, "Absent", status="dns")
    value(db, "SELECT publish_archive(:s,'archive')", s=session)

    def rows(path):
        return client.get("/api/" + path, params={"season_id": season}).json()["items"]

    expected = {r["name"]: r["rank"] for r in rows("standings")}
    assert expected == {"Driver 11": 1, "Driver 12": 2, "Absent": 3, "Retired": 3}
    for report, field in (("comparison", "old_rank"), ("comparison", "new_rank"), ("progression", "place")):
        assert {r["driver_name"]: r[field] for r in rows("reports/" + report)} == expected
    team, = rows("reports/reliability")
    assert (team["known"], team["starts"], team["retirements"], team["dnf_pct"]) == (4, 3, 1, 33.3)
    assert rows("entries")[0]["year"] == 2087


def test_progression_without_historical_points(db, client):
    season, _, session, entry = championship(db, rule=1950)
    add_driver(db, session, entry, "Winner", position=1, status="finished")
    value(db, "SELECT publish_archive(:s,'archive')", s=session)
    report = client.get("/api/reports/progression", params={"season_id": season}).json()
    assert report["items"] == [] and report["total"] == 0
