from dishka import Provider, Scope, provide_all

from .handler import ListSessionsHandler
from .repository import ListSessionsRepository


class ListSessionsProvider(Provider):
    scope = Scope.REQUEST
    operation = provide_all(ListSessionsRepository, ListSessionsHandler)
