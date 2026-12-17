from dishka import Provider, Scope, provide_all

from .handler import GetProtocolHandler
from .repository import GetProtocolRepository


class GetProtocolProvider(Provider):
    scope = Scope.REQUEST
    operation = provide_all(GetProtocolRepository, GetProtocolHandler)
