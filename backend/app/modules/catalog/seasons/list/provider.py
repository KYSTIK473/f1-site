from dishka import Provider, Scope, provide_all

from .handler import ListSeasonsHandler
from .repository import ListSeasonsRepository


class ListSeasonsProvider(Provider):
    scope = Scope.REQUEST
    operation = provide_all(ListSeasonsRepository, ListSeasonsHandler)
