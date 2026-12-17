from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import DeleteRoundHandler
from .repository import DeleteRoundRepository


class DeleteRoundProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(DeleteRoundRepository)

    @provide(provides=DeleteRoundHandler)
    def handler(self, repository: DeleteRoundRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(DeleteRoundHandler(repository), session)
