from dishka import Provider, Scope, provide_all

from .handler import GetSeasonHandler
from .repository import GetSeasonRepository


class GetSeasonProvider(Provider):
    scope = Scope.REQUEST
    operation = provide_all(GetSeasonRepository, GetSeasonHandler)
