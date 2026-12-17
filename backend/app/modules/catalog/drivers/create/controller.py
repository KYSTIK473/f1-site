from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import require_write

from .dto import DriversCreate
from .handler import CreateDriverHandler

router = APIRouter()


@router.post("/admin/drivers", status_code=201)
@inject_sync
def create_drivers(
    data: DriversCreate,
    handler: FromDishka[CreateDriverHandler],
    admin=Depends(require_write),
):
    return handler(data)
