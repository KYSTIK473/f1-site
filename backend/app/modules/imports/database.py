import os
from collections.abc import Iterator
from typing import NewType

from dishka import Provider, Scope, provide
from sqlalchemy import Engine, create_engine, func, select
from sqlalchemy.orm import Session

from app.config import connection_url

ImportEngine = NewType("ImportEngine", Engine)


class ImportSession(Session):
    """A session with the database privileges of the importer."""


class ImportDatabaseProvider(Provider):
    @provide(scope=Scope.APP)
    def engine(self) -> Iterator[ImportEngine]:
        engine = create_engine(os.getenv("IMPORT_DATABASE_URL") or connection_url(), pool_pre_ping=True)
        try:
            yield ImportEngine(engine)
        finally:
            engine.dispose()

    @provide(scope=Scope.REQUEST)
    def session(self, engine: ImportEngine) -> Iterator[ImportSession]:
        with ImportSession(engine) as session:
            yield session


def lock_source(session: Session, source: str) -> None:
    session.execute(select(func.pg_advisory_xact_lock(func.hashtext("f1_import"), func.hashtext(source))))
