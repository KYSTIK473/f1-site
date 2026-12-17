from dishka import Provider, Scope, provide_all

from .handler import GetRuleHandler
from .repository import GetRuleRepository


class GetRuleProvider(Provider):
    scope = Scope.REQUEST
    operation = provide_all(GetRuleRepository, GetRuleHandler)
