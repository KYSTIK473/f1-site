from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import PutResultHandler
from .repository import PutResultRepository


class PutResultProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(PutResultRepository)

    @provide(provides=PutResultHandler)
    def handler(self, repository: PutResultRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(PutResultHandler(repository), session)
