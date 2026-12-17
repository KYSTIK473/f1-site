from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import PatchSeasonHandler
from .repository import PatchSeasonRepository


class PatchSeasonProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(PatchSeasonRepository)

    @provide(provides=PatchSeasonHandler)
    def handler(self, repository: PatchSeasonRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(PatchSeasonHandler(repository), session)
