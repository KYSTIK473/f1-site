from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import DeleteDriverHandler
from .repository import DeleteDriverRepository


class DeleteDriverProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(DeleteDriverRepository)

    @provide(provides=DeleteDriverHandler)
    def handler(self, repository: DeleteDriverRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(DeleteDriverHandler(repository), session)
