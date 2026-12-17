from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import PatchRoundHandler
from .repository import PatchRoundRepository


class PatchRoundProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(PatchRoundRepository)

    @provide(provides=PatchRoundHandler)
    def handler(self, repository: PatchRoundRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(PatchRoundHandler(repository), session)
