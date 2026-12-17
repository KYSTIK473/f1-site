from collections.abc import Iterator

from dishka import Provider, Scope, provide
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import BootstrapHandler
from .repository import BootstrapRepository


class BootstrapProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(BootstrapRepository)

    @provide(provides=BootstrapHandler)
    def handler(self, repository: BootstrapRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(BootstrapHandler(repository), session)

    @provide
    def session(self, engine: Engine) -> Iterator[Session]:
        with Session(engine) as session:
            yield session
