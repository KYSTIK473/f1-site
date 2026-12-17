from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import CreateCircuitHandler
from .repository import CreateCircuitRepository


class CreateCircuitProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(CreateCircuitRepository)

    @provide(provides=CreateCircuitHandler)
    def handler(self, repository: CreateCircuitRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(CreateCircuitHandler(repository), session)
