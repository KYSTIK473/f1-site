from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import DeleteSeasonHandler
from .repository import DeleteSeasonRepository


class DeleteSeasonProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(DeleteSeasonRepository)

    @provide(provides=DeleteSeasonHandler)
    def handler(self, repository: DeleteSeasonRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(DeleteSeasonHandler(repository), session)
