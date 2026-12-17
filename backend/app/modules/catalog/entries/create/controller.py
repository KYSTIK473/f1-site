from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import require_write

from .dto import EntriesCreate
from .handler import CreateEntryHandler

router = APIRouter()


@router.post("/admin/entries", status_code=201)
@inject_sync
def create_entries(
    data: EntriesCreate,
    handler: FromDishka[CreateEntryHandler],
    admin=Depends(require_write),
):
    return handler(data)
