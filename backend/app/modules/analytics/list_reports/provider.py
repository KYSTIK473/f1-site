from dishka import Provider, Scope, provide

from .handler import ListReportsHandler


class ListReportsProvider(Provider):
    scope = Scope.REQUEST
    handler = provide(ListReportsHandler)
