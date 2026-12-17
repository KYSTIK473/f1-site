import logging
import time
import uuid
from contextlib import asynccontextmanager

from dishka import Provider
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import DBAPIError

from app.container import build_container
from app.errors import (
    AccessDenied,
    AuthenticationRequired,
    Conflict,
    InvalidInput,
    NotFound,
    OperationError,
)
from app.modules.analytics.router import router as analytics_router
from app.modules.auth.router import router as auth_router
from app.modules.catalog.router import router as catalog_router
from app.modules.diagnostics.router import router as diagnostics_router
from app.modules.game.router import router as game_router
from app.modules.imports.router import router as imports_router
from app.modules.results.router import router as results_router
from app.modules.standings.router import router as standings_router

logger = logging.getLogger("uvicorn.error")


async def timing(request: Request, call_next):
    request_id = uuid.uuid4().hex
    start = time.monotonic()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        response.headers["X-Request-ID"] = request_id
        if request.url.path.startswith(("/api/admin/", "/api/auth/")):
            response.headers["Cache-Control"] = "no-store"
        return response
    finally:
        route = request.scope.get("route")
        logger.info(
            "request=%s route=%s status=%s ms=%.1f",
            request_id,
            getattr(route, "path", request.url.path),
            status,
            (time.monotonic() - start) * 1000,
        )


async def operation_error(request: Request, exc: OperationError):
    statuses = {
        AuthenticationRequired: 401,
        AccessDenied: 403,
        NotFound: 404,
        Conflict: 409,
        InvalidInput: 422,
    }
    return JSONResponse(status_code=statuses[type(exc)], content={"detail": str(exc)})


async def database_error(request, exc):
    code = getattr(exc.orig, "sqlstate", None)
    status = {
        "P0002": 404,
        "23505": 409,
        "55000": 409,
        "40001": 409,
        "40P01": 409,
        "23503": 422,
        "23502": 422,
        "23514": 422,
        "22023": 422,
        "22P02": 422,
        "22003": 422,
        "22001": 422,
    }.get(code, 500)
    messages = {
        "P0002": "Запись не найдена",
        "23505": "Такая запись уже существует",
        "23503": "Связанные записи препятствуют операции",
        "23502": "Заполните обязательные поля",
    }
    if status == 500:
        logger.error("Database request failed: %s", code)
    detail = messages.get(code)
    if not detail and status < 500:
        detail = getattr(getattr(exc.orig, "diag", None), "message_primary", None)
    return JSONResponse(
        status_code=status, content={"detail": detail or "Ошибка операции с базой данных"}
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        yield
    finally:
        app.state.dishka_container.close()


def create_app(*overrides: Provider) -> FastAPI:
    app = FastAPI(
        lifespan=lifespan,
        title="F1 Stats",
        version="1.0",
        docs_url="/api/docs",
        openapi_url="/api/openapi.json",
        redoc_url=None,
    )
    for router in (
        auth_router,
        catalog_router,
        results_router,
        standings_router,
        analytics_router,
        imports_router,
        game_router,
        diagnostics_router,
    ):
        app.include_router(router, prefix="/api")
    app.middleware("http")(timing)
    app.add_exception_handler(OperationError, operation_error)
    app.add_exception_handler(DBAPIError, database_error)
    setup_dishka(build_container(*overrides), app)
    return app


app = create_app()
