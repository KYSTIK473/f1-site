from dishka import Provider, Scope, provide_all

from .handler import ListConstructorsHandler
from .repository import ListConstructorsRepository


class ListConstructorsProvider(Provider):
    scope = Scope.REQUEST
    operation = provide_all(ListConstructorsRepository, ListConstructorsHandler)
