from fastapi import APIRouter

from .list_batches.controller import router as list_batches
from .list_conflicts.controller import router as list_conflicts
from .load_package.controller import router as load_package
from .resolve_conflict.controller import router as resolve_conflict

router = APIRouter(prefix="/admin/imports", tags=["imports"])
router.include_router(list_batches)
router.include_router(list_conflicts)
router.include_router(load_package)
router.include_router(resolve_conflict)
