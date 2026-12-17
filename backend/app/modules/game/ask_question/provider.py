from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import AskQuestionHandler
from .repository import AskQuestionRepository


class AskQuestionProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(AskQuestionRepository)

    @provide(provides=AskQuestionHandler)
    def handler(self, repository: AskQuestionRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(AskQuestionHandler(repository), session)
