from dishka import Provider, Scope, provide

from .handler import ListConflictsHandler
from .repository import ListConflictsRepository


class ListConflictsProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(ListConflictsRepository)
    handler = provide(ListConflictsHandler)
