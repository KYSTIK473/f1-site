from fastapi import APIRouter

from .get_standings.controller import router as get_standings

router = APIRouter(tags=["standings"])
router.include_router(get_standings)
