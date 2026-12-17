from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import CreateSessionHandler
from .repository import CreateSessionRepository


class CreateSessionProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(CreateSessionRepository)

    @provide(provides=CreateSessionHandler)
    def handler(self, repository: CreateSessionRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(CreateSessionHandler(repository), session)
