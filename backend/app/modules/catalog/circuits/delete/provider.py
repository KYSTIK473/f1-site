from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import DeleteCircuitHandler
from .repository import DeleteCircuitRepository


class DeleteCircuitProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(DeleteCircuitRepository)

    @provide(provides=DeleteCircuitHandler)
    def handler(self, repository: DeleteCircuitRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(DeleteCircuitHandler(repository), session)
