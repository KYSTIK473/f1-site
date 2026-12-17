"""Use a disposable PostgreSQL database per test session, never clean a supplied database."""

import os
import uuid
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from dishka import Provider, Scope, provide
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL, make_url
from sqlalchemy.orm import Session


@pytest.fixture(scope="session")
def db_url():
    url = os.getenv("TEST_DATABASE_URL")
    if not url and os.getenv("TEST_PGHOST"):
        url = URL.create(
            "postgresql+psycopg",
            username="postgres",
            password=os.environ["PGPASSWORD"],
            host=os.environ["TEST_PGHOST"],
            database="postgres",
        )
    if not url:
        pytest.fail("Set TEST_DATABASE_URL to a dedicated PostgreSQL maintenance DB with CREATEDB")
    maintenance = create_engine(url, isolation_level="AUTOCOMMIT")
    name = "f1_test_" + uuid.uuid4().hex
    try:
        with maintenance.connect() as conn:
            conn.exec_driver_sql(f'CREATE DATABASE "{name}"')
        try:
            yield make_url(url).set(database=name).render_as_string(hide_password=False)
        finally:
            with maintenance.connect() as conn:
                conn.exec_driver_sql(f'DROP DATABASE "{name}" WITH (FORCE)')
    finally:
        maintenance.dispose()


@pytest.fixture(scope="session")
def db_engine(db_url):
    engine = create_engine(db_url)
    cfg = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    with engine.begin() as conn:
        cfg.attributes["connection"] = conn
        command.upgrade(cfg, "head")
    yield engine
    engine.dispose()


@pytest.fixture
def db(db_engine):
    with db_engine.connect() as connection:
        outer = connection.begin()
        with Session(bind=connection, join_transaction_mode="create_savepoint") as session:
            yield session
        outer.rollback()


@pytest.fixture
def client(db):
    from app.main import create_app
    from app.modules.imports.database import ImportSession

    class TestSessionProvider(Provider):
        # Keep both web and importer writes inside the fixture's rollback boundary.
        # The role/concurrency tests use independent PostgreSQL connections.
        @provide(scope=Scope.REQUEST, override=True)
        def import_session(self) -> Iterator[ImportSession]:
            with ImportSession(bind=db.connection(), join_transaction_mode="create_savepoint") as session:
                yield session

        @provide(scope=Scope.REQUEST, override=True)
        def web_session(self, session: ImportSession) -> Session:
            return session

    with TestClient(create_app(TestSessionProvider())) as connection:
        yield connection


@pytest.fixture
def admin(client, db):
    from app.modules.auth.passwords import password_hash

    db.execute(
        text("INSERT INTO admin_users(username,password_hash) VALUES ('test-admin',:hash)"),
        {"hash": password_hash("session-test-password")},
    )
    db.commit()
    response = client.post(
        "/api/auth/login", json={"username": "test-admin", "password": "session-test-password"}
    )
    assert response.status_code == 200, response.text
    return {"X-CSRF-Token": response.json()["csrf_token"]}
