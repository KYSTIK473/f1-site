from fastapi import APIRouter

from .correct_result.controller import router as correct_result
from .disqualify_result.controller import router as disqualify_result
from .get_protocol.controller import router as get_protocol
from .list_audit.controller import router as list_audit
from .publish_session.controller import router as publish_session
from .put_result.controller import router as put_result
from .remove_result.controller import router as remove_result

router = APIRouter(tags=["results"])
router.include_router(get_protocol)
router.include_router(put_result)
router.include_router(remove_result)
router.include_router(correct_result)
router.include_router(publish_session)
router.include_router(disqualify_result)
router.include_router(list_audit)
