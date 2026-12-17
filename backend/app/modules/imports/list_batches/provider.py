from dishka import Provider, Scope, provide

from .handler import ListBatchesHandler
from .repository import ListBatchesRepository


class ListBatchesProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(ListBatchesRepository)
    handler = provide(ListBatchesHandler)
