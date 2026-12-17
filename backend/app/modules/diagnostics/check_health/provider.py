from dishka import Provider, Scope, provide_all

from .handler import CheckHealthHandler
from .repository import HealthRepository


class CheckHealthProvider(Provider):
    scope = Scope.REQUEST
    operation = provide_all(HealthRepository, CheckHealthHandler)
