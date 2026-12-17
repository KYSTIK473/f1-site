from dishka import Provider, Scope, provide_all

from .handler import ListAuditHandler
from .repository import ListAuditRepository


class ListAuditProvider(Provider):
    scope = Scope.REQUEST
    operation = provide_all(ListAuditRepository, ListAuditHandler)
