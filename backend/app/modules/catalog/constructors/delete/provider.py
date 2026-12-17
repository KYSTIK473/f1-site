from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import DeleteConstructorHandler
from .repository import DeleteConstructorRepository


class DeleteConstructorProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(DeleteConstructorRepository)

    @provide(provides=DeleteConstructorHandler)
    def handler(self, repository: DeleteConstructorRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(DeleteConstructorHandler(repository), session)
