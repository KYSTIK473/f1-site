from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import RemoveResultHandler
from .repository import RemoveResultRepository


class RemoveResultProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(RemoveResultRepository)

    @provide(provides=RemoveResultHandler)
    def handler(self, repository: RemoveResultRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(RemoveResultHandler(repository), session)
