from dishka import Provider, Scope, provide_all

from .handler import GetDriverHandler
from .repository import GetDriverRepository


class GetDriverProvider(Provider):
    scope = Scope.REQUEST
    operation = provide_all(GetDriverRepository, GetDriverHandler)
