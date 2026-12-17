from dishka import Provider, Scope, provide

from .get_session.provider import GetSessionProvider
from .login.provider import LoginProvider
from .logout.provider import LogoutProvider
from .session_repository import AdminSessionRepository


class AdminSessionProvider(Provider):
    session_repository = provide(AdminSessionRepository, scope=Scope.REQUEST)


providers = (
    AdminSessionProvider(),
    LoginProvider(),
    GetSessionProvider(),
    LogoutProvider(),
)
