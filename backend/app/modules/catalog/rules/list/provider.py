from dishka import Provider, Scope, provide_all

from .handler import ListRulesHandler
from .repository import ListRulesRepository


class ListRulesProvider(Provider):
    scope = Scope.REQUEST
    operation = provide_all(ListRulesRepository, ListRulesHandler)
