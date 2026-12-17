from collections.abc import Iterator

from dishka import Container, Provider, Scope, make_container, provide
from dishka.integrations.fastapi import FastapiProvider
from fastapi import Request
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from app.db import EngineProvider
from app.modules.analytics.providers import providers as analytics
from app.modules.auth.providers import providers as auth
from app.modules.catalog.providers import providers as catalog
from app.modules.diagnostics.providers import providers as diagnostics
from app.modules.game.providers import providers as game
from app.modules.imports.providers import providers as imports
from app.modules.results.providers import providers as results
from app.modules.standings.providers import providers as standings


class WebSessionProvider(Provider):
    @provide(scope=Scope.REQUEST)
    def session(self, engine: Engine, request: Request) -> Iterator[Session]:
        # A page, its total and its scoring version share one database snapshot.
        bind = engine
        if request.method in {"GET", "HEAD"}:
            bind = engine.execution_options(isolation_level="REPEATABLE READ", postgresql_readonly=True)
        with Session(bind) as session:
            yield session


def build_container(*overrides: Provider) -> Container:
    return make_container(
        FastapiProvider(),
        EngineProvider(),
        WebSessionProvider(),
        *auth,
        *catalog,
        *results,
        *standings,
        *analytics,
        *imports,
        *game,
        *diagnostics,
        *overrides,
    )
