from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import LogoutHandler
from .repository import LogoutRepository


class LogoutProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(LogoutRepository)

    @provide(provides=LogoutHandler)
    def handler(self, repository: LogoutRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(LogoutHandler(repository), session)
