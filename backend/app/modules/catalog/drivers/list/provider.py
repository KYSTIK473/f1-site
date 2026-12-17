from dishka import Provider, Scope, provide_all

from .handler import ListDriversHandler
from .repository import ListDriversRepository


class ListDriversProvider(Provider):
    scope = Scope.REQUEST
    operation = provide_all(ListDriversRepository, ListDriversHandler)
