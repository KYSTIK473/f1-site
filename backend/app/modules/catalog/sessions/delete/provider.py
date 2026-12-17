from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import DeleteSessionHandler
from .repository import DeleteSessionRepository


class DeleteSessionProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(DeleteSessionRepository)

    @provide(provides=DeleteSessionHandler)
    def handler(self, repository: DeleteSessionRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(DeleteSessionHandler(repository), session)
