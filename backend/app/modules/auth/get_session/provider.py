from dishka import Provider, Scope, provide

from .handler import GetSessionHandler


class GetSessionProvider(Provider):
    scope = Scope.REQUEST
    operation = provide(GetSessionHandler)
