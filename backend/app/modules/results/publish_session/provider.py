from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import PublishSessionHandler
from .repository import PublishSessionRepository


class PublishSessionProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(PublishSessionRepository)

    @provide(provides=PublishSessionHandler)
    def handler(self, repository: PublishSessionRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(PublishSessionHandler(repository), session)
