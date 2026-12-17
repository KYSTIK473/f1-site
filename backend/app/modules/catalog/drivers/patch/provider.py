from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import PatchDriverHandler
from .repository import PatchDriverRepository


class PatchDriverProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(PatchDriverRepository)

    @provide(provides=PatchDriverHandler)
    def handler(self, repository: PatchDriverRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(PatchDriverHandler(repository), session)
