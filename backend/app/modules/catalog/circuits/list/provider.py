from dishka import Provider, Scope, provide_all

from .handler import ListCircuitsHandler
from .repository import ListCircuitsRepository


class ListCircuitsProvider(Provider):
    scope = Scope.REQUEST
    operation = provide_all(ListCircuitsRepository, ListCircuitsHandler)
