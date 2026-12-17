from dishka import Provider, Scope, provide

from app.unit_of_work import UnitOfWorkDecorator

from ..database import ImportSession
from .handler import ResolveConflictHandler
from .repository import ResolveConflictRepository


class ResolveConflictProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(ResolveConflictRepository)

    @provide(provides=ResolveConflictHandler)
    def handler(
        self, repository: ResolveConflictRepository, session: ImportSession
    ) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(ResolveConflictHandler(repository), session)
