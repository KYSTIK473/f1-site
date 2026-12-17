from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import CreateDriverHandler
from .repository import CreateDriverRepository


class CreateDriverProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(CreateDriverRepository)

    @provide(provides=CreateDriverHandler)
    def handler(self, repository: CreateDriverRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(CreateDriverHandler(repository), session)
