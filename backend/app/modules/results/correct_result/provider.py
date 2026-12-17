from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import CorrectResultHandler
from .repository import CorrectResultRepository


class CorrectResultProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(CorrectResultRepository)

    @provide(provides=CorrectResultHandler)
    def handler(self, repository: CorrectResultRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(CorrectResultHandler(repository), session)
