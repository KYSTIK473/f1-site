from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import DeleteEntryHandler
from .repository import DeleteEntryRepository


class DeleteEntryProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(DeleteEntryRepository)

    @provide(provides=DeleteEntryHandler)
    def handler(self, repository: DeleteEntryRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(DeleteEntryHandler(repository), session)
