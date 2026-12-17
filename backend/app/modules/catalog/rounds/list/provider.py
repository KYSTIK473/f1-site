from dishka import Provider, Scope, provide_all

from .handler import ListRoundsHandler
from .repository import ListRoundsRepository


class ListRoundsProvider(Provider):
    scope = Scope.REQUEST
    operation = provide_all(ListRoundsRepository, ListRoundsHandler)
