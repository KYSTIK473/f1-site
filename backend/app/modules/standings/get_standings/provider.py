from dishka import Provider, Scope, provide_all

from .handler import GetStandingsHandler
from .repository import StandingsRepository


class GetStandingsProvider(Provider):
    scope = Scope.REQUEST
    operation = provide_all(StandingsRepository, GetStandingsHandler)
