from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import PatchCircuitHandler
from .repository import PatchCircuitRepository


class PatchCircuitProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(PatchCircuitRepository)

    @provide(provides=PatchCircuitHandler)
    def handler(self, repository: PatchCircuitRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(PatchCircuitHandler(repository), session)
