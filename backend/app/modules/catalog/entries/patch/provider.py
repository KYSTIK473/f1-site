from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import PatchEntryHandler
from .repository import PatchEntryRepository


class PatchEntryProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(PatchEntryRepository)

    @provide(provides=PatchEntryHandler)
    def handler(self, repository: PatchEntryRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(PatchEntryHandler(repository), session)
