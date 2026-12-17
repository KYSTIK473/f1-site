from fastapi import APIRouter

from .check_health.controller import router as check_health

router = APIRouter(tags=["diagnostics"])
router.include_router(check_health)
