from .get_report.provider import GetReportProvider
from .list_reports.provider import ListReportsProvider
from .refresh_careers.provider import RefreshCareersProvider

providers = (
    GetReportProvider(),
    ListReportsProvider(),
    RefreshCareersProvider(),
)
