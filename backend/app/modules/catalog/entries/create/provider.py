from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import CreateEntryHandler
from .repository import CreateEntryRepository


class CreateEntryProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(CreateEntryRepository)

    @provide(provides=CreateEntryHandler)
    def handler(self, repository: CreateEntryRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(CreateEntryHandler(repository), session)
