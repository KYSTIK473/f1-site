from dishka.integrations.fastapi import FromDishka, inject_sync
from fastapi import APIRouter, Depends, HTTPException

from app.modules.auth.dependencies import require_write

from ..package import data_directory
from .handler import LoadPackageHandler

router = APIRouter()


@router.post("/demo")
@inject_sync
def repeat_demo(handler: FromDishka[LoadPackageHandler], admin=Depends(require_write)):
    batch = handler(data_directory() / "demo.json")
    if batch["state"] == "failed":
        raise HTTPException(422, f"Пакет {batch['id']}: {batch['error']}")
    return batch
