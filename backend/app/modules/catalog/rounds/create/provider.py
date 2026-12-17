from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import CreateRoundHandler
from .repository import CreateRoundRepository


class CreateRoundProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(CreateRoundRepository)

    @provide(provides=CreateRoundHandler)
    def handler(self, repository: CreateRoundRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(CreateRoundHandler(repository), session)
