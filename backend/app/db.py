from collections.abc import Iterator

from dishka import Provider, Scope, provide
from sqlalchemy import Engine, create_engine

from app.config import connection_url


class EngineProvider(Provider):
    @provide(scope=Scope.APP)
    def engine(self) -> Iterator[Engine]:
        engine = create_engine(connection_url(), pool_pre_ping=True)
        try:
            yield engine
        finally:
            engine.dispose()
