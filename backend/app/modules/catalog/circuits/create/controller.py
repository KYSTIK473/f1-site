from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import require_write

from .dto import CircuitsCreate
from .handler import CreateCircuitHandler

router = APIRouter()


@router.post("/admin/circuits", status_code=201)
@inject_sync
def create_circuits(
    data: CircuitsCreate,
    handler: FromDishka[CreateCircuitHandler],
    admin=Depends(require_write),
):
    return handler(data)
