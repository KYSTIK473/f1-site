from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import AnswerQuestionHandler
from .repository import AnswerQuestionRepository


class AnswerQuestionProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(AnswerQuestionRepository)

    @provide(provides=AnswerQuestionHandler)
    def handler(self, repository: AnswerQuestionRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(AnswerQuestionHandler(repository), session)
