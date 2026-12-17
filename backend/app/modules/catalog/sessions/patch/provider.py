from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import PatchSessionHandler
from .repository import PatchSessionRepository


class PatchSessionProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(PatchSessionRepository)

    @provide(provides=PatchSessionHandler)
    def handler(self, repository: PatchSessionRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(PatchSessionHandler(repository), session)
