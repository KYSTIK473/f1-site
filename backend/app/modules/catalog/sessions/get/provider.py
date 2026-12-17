from dishka import Provider, Scope, provide_all

from .handler import GetSessionHandler
from .repository import GetSessionRepository


class GetSessionProvider(Provider):
    scope = Scope.REQUEST
    operation = provide_all(GetSessionRepository, GetSessionHandler)
