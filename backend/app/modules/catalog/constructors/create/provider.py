from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import CreateConstructorHandler
from .repository import CreateConstructorRepository


class CreateConstructorProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(CreateConstructorRepository)

    @provide(provides=CreateConstructorHandler)
    def handler(self, repository: CreateConstructorRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(CreateConstructorHandler(repository), session)
