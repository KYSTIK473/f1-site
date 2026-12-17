from dishka import Provider, Scope, provide_all

from .handler import GetRoundHandler
from .repository import GetRoundRepository


class GetRoundProvider(Provider):
    scope = Scope.REQUEST
    operation = provide_all(GetRoundRepository, GetRoundHandler)
