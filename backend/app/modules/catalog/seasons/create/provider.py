from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import CreateSeasonHandler
from .repository import CreateSeasonRepository


class CreateSeasonProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(CreateSeasonRepository)

    @provide(provides=CreateSeasonHandler)
    def handler(self, repository: CreateSeasonRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(CreateSeasonHandler(repository), session)
