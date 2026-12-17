from dishka import Provider, Scope, provide_all

from .handler import GetCircuitHandler
from .repository import GetCircuitRepository


class GetCircuitProvider(Provider):
    scope = Scope.REQUEST
    operation = provide_all(GetCircuitRepository, GetCircuitHandler)
