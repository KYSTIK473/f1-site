from fastapi import APIRouter

from .get_session.controller import router as get_session
from .login.controller import router as login
from .logout.controller import router as logout

router = APIRouter(prefix="/auth", tags=["auth"])
router.include_router(login)
router.include_router(get_session)
router.include_router(logout)
