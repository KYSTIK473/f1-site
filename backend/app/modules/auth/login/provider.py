from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import LoginHandler
from .repository import LoginRepository


class LoginProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(LoginRepository)

    @provide(provides=LoginHandler)
    def handler(self, repository: LoginRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(LoginHandler(repository), session)
