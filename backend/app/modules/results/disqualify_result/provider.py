from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import DisqualifyResultHandler
from .repository import DisqualifyResultRepository


class DisqualifyResultProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(DisqualifyResultRepository)

    @provide(provides=DisqualifyResultHandler)
    def handler(self, repository: DisqualifyResultRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(DisqualifyResultHandler(repository), session)
