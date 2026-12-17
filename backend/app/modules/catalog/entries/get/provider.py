from dishka import Provider, Scope, provide_all

from .handler import GetEntryHandler
from .repository import GetEntryRepository


class GetEntryProvider(Provider):
    scope = Scope.REQUEST
    operation = provide_all(GetEntryRepository, GetEntryHandler)
