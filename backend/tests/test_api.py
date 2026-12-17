from pathlib import Path

import pytest
from sqlalchemy import text

from .import_support import load_file


@pytest.fixture
def demo(db):
    package = Path(__file__).resolve().parents[2] / "data" / "demo.json"
    batch = load_file(db.connection(), package)
    assert batch["state"] == "done", batch["error"]
    return db.scalar(text("SELECT id FROM seasons WHERE year=2099"))


def test_session_permissions_and_catalog_lifecycle(client, db, admin):
    path = "/api/admin/drivers"
    denied = client.post(path, json={"name": "Тест"})
    assert denied.status_code == 403
    created = client.post(path, headers=admin, json={"name": "Тест"})
    assert created.status_code == 201
    driver = created.json()
    assert driver["nationality"] is None
    sid = driver["id"]
    assert (
        client.patch(f"{path}/{sid}", headers=admin, json={"nationality": "French"}).json()[
            "nationality"
        ]
        == "French"
    )
    assert (
        client.get("/api/drivers", params={"q": "Тест", "limit": 1}).json()["items"][0]["id"] == sid
    )
    assert client.patch(f"{path}/{sid}", headers=admin, json={"bogus": 1}).status_code == 422
    assert client.delete(f"{path}/{sid}", headers=admin).status_code == 204
    assert client.get(f"/api/drivers/{sid}").status_code == 404
    assert client.post("/api/auth/logout", headers=admin).status_code == 204
    assert client.get("/api/auth/me").status_code == 401
    assert client.post(path, headers=admin, json={"name": "Тест"}).status_code == 401
    assert (
        client.post(
            "/api/auth/login", json={"username": "nobody", "password": "incorrect"}
        ).status_code
        == 401
    )


def test_lists_and_profiles(client, demo):
    assert client.get("/api/seasons?q=2099").json()["items"][0]["id"] == demo
    for catalog in (
        "seasons",
        "circuits",
        "drivers",
        "constructors",
        "rounds",
        "sessions",
        "entries",
        "rules",
    ):
        page = client.get(f"/api/{catalog}", params={"limit": 1}).json()
        assert page["total"] > 0
        assert page["offset"] == 0 and len(page["items"]) == 1
    assert (
        client.get("/api/rounds", params={"season_id": demo, "limit": 1, "offset": 1}).json()[
            "items"
        ][0]["number"]
        == 2
    )
    assert client.get("/api/drivers", params={"sort": "made_up"}).status_code == 422
    for path, name in [
        ("drivers", "Iris Vale"),
        ("constructors", "Nova Racing"),
        ("circuits", "North Harbour"),
    ]:
        row = client.get("/api/" + path, params={"q": name}).json()["items"][0]
        history = client.get(f"/api/{path}/{row['id']}").json()["history"]
        assert history and history[0]["year"] == 2099
    assert client.get("/api/rounds", params={"season_id": -1}).json()["total"] == 0


def test_constructor_lineage_links_both_directions(client, admin):
    origin = client.post(
        "/api/admin/constructors", headers=admin, json={"name": "Origin GP"}
    ).json()
    team = client.post(
        "/api/admin/constructors",
        headers=admin,
        json={"name": "New GP", "predecessor_id": origin["id"]},
    ).json()
    assert team["predecessor_name"] == "Origin GP"
    assert client.get(f"/api/constructors/{origin['id']}").json()["successors"] == [
        {"id": team["id"], "name": "New GP"}
    ]


def test_published_archive_distance_through_catalog(client, demo, admin):
    event = client.get("/api/rounds", params={"season_id": demo, "limit": 1}).json()["items"][0]
    sessions = client.get(f"/api/rounds/{event['id']}").json()["sessions"]
    race = next(s for s in sessions if s["kind"] == "race")
    url = f"/api/admin/sessions/{race['id']}"
    protocol = f"/api/sessions/{race['id']}/protocol"
    assert client.patch(url, headers=admin, json={"full_points": False}).status_code == 200
    assert client.get(protocol).json()["items"][0]["historical_points"] is None
    assert client.patch(url, headers=admin, json={"full_points": True}).status_code == 200
    assert client.get(protocol).json()["items"][0]["historical_points"] == 26


def test_create_fill_publish_correct_and_dsq(client, db, admin):
    def create(collection, **values):
        response = client.post("/api/admin/" + collection, json=values, headers=admin)
        assert response.status_code == 201, response.text
        return response.json()["id"]

    rule = db.scalar(text("SELECT id FROM rule_sets WHERE active"))
    season = create("seasons", year=3001, name="API season", rule_id=rule)
    circuit = create("circuits", name="API circuit")
    constructor = create("constructors", name="API constructor")
    event = create("rounds", name="API race", season_id=season, circuit_id=circuit, number=1)
    assert client.get(f"/api/rounds/{event}").json()["race_date"] is None
    path = f"/api/admin/rounds/{event}"
    assert client.patch(path, json={"race_date": "3001-02-29"}, headers=admin).status_code == 422
    assert (
        client.patch(path, json={"race_date": "3001-03-16"}, headers=admin).json()["race_date"]
        == "3001-03-16"
    )
    session = create("sessions", round_id=event, kind="race")
    entry = create("entries", season_id=season, constructor_id=constructor)
    assert client.get(f"/api/rounds/{event}").json()["sessions"][0]["id"] == session
    driver1, driver2 = [create("drivers", name=name) for name in ("Alpha", "Beta")]
    base = f"/api/admin/sessions/{session}"
    assert client.post(base + "/publish", headers=admin).status_code == 422
    pids = []
    for pos, driver_id in enumerate([driver1, driver2], 1):
        response = client.put(
            base + "/results",
            headers=admin,
            json={
                "driver_id": driver_id,
                "entry_id": entry,
                "values": {"position": pos, "grid": pos, "status": "finished"},
            },
        )
        assert response.status_code == 200, response.text
        pids.append(response.json()["participation_id"])
    assert client.post(base + "/publish", headers=admin).status_code == 200
    assert client.post(base + "/publish", headers=admin).status_code == 409
    protocol = f"/api/sessions/{session}/protocol"
    assert [r["historical_points"] for r in client.get(protocol).json()["items"]] == [25, 18]
    correction = client.patch(
        f"{base}/results/{pids[1]}", headers=admin, json={"values": {"position": 1}}
    )
    assert correction.status_code == 200, correction.text
    assert [r["driver_id"] for r in client.get(protocol).json()["items"]] == [driver2, driver1]
    assert client.post(f"{base}/results/{pids[1]}/disqualify", headers=admin).status_code == 200
    rows = client.get(protocol).json()["items"]
    assert [(r["driver_id"], r["historical_points"]) for r in rows] == [(driver1, 25), (driver2, 0)]
    assert rows[-1]["position"] is None and rows[-1]["status"] == "dsq"
    assert client.get("/api/admin/audit").json()["items"][0]["actor"] == "test-admin"
    assert client.delete(f"/api/admin/entries/{entry}", headers=admin).status_code == 422


def test_reports_and_standings_on_control_season(client, demo, admin):
    def report(key):
        response = client.get("/api/reports/" + key, params={"season_id": demo})
        assert response.status_code == 200, response.text
        return response.json()["items"]

    for key in [row["key"] for row in client.get("/api/reports").json()["items"]]:
        report(key)
    duel = report("duels")[0]
    assert (duel["driver"], duel["teammate"], duel["wins"]) == ("Iris Vale", "Leon Hart", 1)
    assert {(r["driver_name"], r["gained"]) for r in report("gains")} == {
        ("Iris Vale", 1),
        ("Noor Malik", 1),
    }
    comparison = next(r for r in report("comparison") if r["driver_name"] == "Iris Vale")
    assert (comparison["historic"], comparison["modern"]) == (33, 32)
    assert (
        next(r for r in report("reliability") if r["constructor_name"] == "Orion GP")["dnf_pct"]
        == 50
    )
    assert client.post("/api/admin/reports/refresh", headers=admin).status_code == 200
    assert next(r for r in report("careers") if r["driver_name"] == "Iris Vale")["wins"] == 1
    page = client.get(
        "/api/reports/grid", params={"season_id": demo, "limit": 1, "offset": 1}
    ).json()
    assert len(page["items"]) == 1 and page["total"] == 4
    for group, name, points in [("drivers", "Iris Vale", 33), ("constructors", "Nova Racing", 59)]:
        winner = client.get("/api/standings", params={"group": group, "season_id": demo}).json()[
            "items"
        ][0]
        assert (winner["name"], winner["points"], winner["rank"]) == (name, points, 1)
    assert client.get("/api/reports/no_such_report").status_code == 404


def test_admin_import_and_resolution_through_http(client, admin):
    imports = "/api/admin/imports"
    assert client.post(f"{imports}/demo").status_code == 403
    first = client.post(f"{imports}/demo", headers=admin)
    assert first.status_code == 200 and first.json()["state"] == "done"

    driver = client.get("/api/drivers", params={"q": "Iris Vale"}).json()["items"][0]
    path = f"/api/admin/drivers/{driver['id']}"
    assert client.patch(path, json={"nationality": "Finnish"}, headers=admin).status_code == 200
    assert client.post(f"{imports}/demo", headers=admin).json()["conflicts"] == 1
    conflict, = client.get(f"{imports}/conflicts", params={"state": "open"}).json()["items"]
    resolve = f"{imports}/conflicts/{conflict['id']}/resolve"
    assert client.post(resolve, json={"decision": "accept"}, headers=admin).json()["state"] == "accepted"
    assert client.get(f"/api/drivers/{driver['id']}").json()["nationality"] == "British"
    assert client.post(resolve, json={"decision": "keep"}, headers=admin).status_code == 409


def test_game_snapshot_and_draft_visibility(client, db, demo):
    draft = db.scalar(
        text(
            "SELECT id FROM sessions WHERE state='draft' AND round_id IN (SELECT id FROM rounds WHERE season_id=:s)"
        ),
        {"s": demo},
    )
    assert client.get(f"/api/sessions/{draft}/protocol").status_code == 403
    response = client.post("/api/game/questions")
    assert response.status_code == 201, response.text
    question = response.json()
    assert len(question["options"]) >= 2 and "correct_driver_id" not in question
    path = f"/api/game/questions/{question['id']}/answer"
    assert client.post(path, json={"driver_id": -1}).status_code == 422
    original = (
        db.execute(
            text("SELECT correct_driver_id,explanation FROM quiz_questions WHERE id=:id"),
            {"id": question["id"]},
        )
        .mappings()
        .one()
    )
    db.execute(
        text("UPDATE drivers SET name='Изменённое имя' WHERE id=:id"),
        {"id": original["correct_driver_id"]},
    )
    answer = client.post(path, json={"driver_id": original["correct_driver_id"]}).json()
    assert answer["correct"] is True and answer["explanation"] == original["explanation"]
    assert client.post(path, json={"driver_id": original["correct_driver_id"]}).json() == answer
    other = next(o["id"] for o in question["options"] if o["id"] != original["correct_driver_id"])
    assert client.post(path, json={"driver_id": other}).status_code == 409
