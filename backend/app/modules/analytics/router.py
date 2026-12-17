from fastapi import APIRouter

from .get_report.controller import router as get_report
from .list_reports.controller import router as list_reports
from .refresh_careers.controller import router as refresh_careers

router = APIRouter(tags=["analytics"])
router.include_router(list_reports)
router.include_router(get_report)
router.include_router(refresh_careers)
