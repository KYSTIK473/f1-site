from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import PatchConstructorHandler
from .repository import PatchConstructorRepository


class PatchConstructorProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(PatchConstructorRepository)

    @provide(provides=PatchConstructorHandler)
    def handler(self, repository: PatchConstructorRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(PatchConstructorHandler(repository), session)
