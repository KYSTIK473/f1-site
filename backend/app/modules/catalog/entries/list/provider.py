from dishka import Provider, Scope, provide_all

from .handler import ListEntriesHandler
from .repository import ListEntriesRepository


class ListEntriesProvider(Provider):
    scope = Scope.REQUEST
    operation = provide_all(ListEntriesRepository, ListEntriesHandler)
