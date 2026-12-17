from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import require_write

from .dto import ConstructorsCreate
from .handler import CreateConstructorHandler

router = APIRouter()


@router.post("/admin/constructors", status_code=201)
@inject_sync
def create_constructors(
    data: ConstructorsCreate,
    handler: FromDishka[CreateConstructorHandler],
    admin=Depends(require_write),
):
    return handler(data)
