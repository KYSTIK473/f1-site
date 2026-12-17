from dishka import Provider, Scope, provide_all

from .handler import GetReportHandler
from .repository import ReportRepository


class GetReportProvider(Provider):
    scope = Scope.REQUEST
    operation = provide_all(ReportRepository, GetReportHandler)
