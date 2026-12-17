from dishka import Provider, Scope, provide_all

from .handler import GetConstructorHandler
from .repository import GetConstructorRepository


class GetConstructorProvider(Provider):
    scope = Scope.REQUEST
    operation = provide_all(GetConstructorRepository, GetConstructorHandler)
