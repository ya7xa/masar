from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from sqlalchemy import text

from app.core import errors
from app.core.config import get_settings
from app.core.db import dispose_engine, get_sessionmaker
from app.core.metrics import metrics_response
from app.core.middleware import GuardMiddleware, configure_logging
from app.modules.admin.router import router as admin_router
from app.modules.content.router import router as content_router
from app.modules.directory.router import router as directory_router
from app.modules.funding.router import router as funding_router
from app.modules.identity.router import router as identity_router
from app.modules.plans.router import router as plans_router
from app.modules.reference.router import router as reference_router
from app.modules.reminders.router import router as reminders_router
from app.modules.search.router import router as search_router


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    configure_logging()
    yield
    await dispose_engine()


def create_app() -> FastAPI:
    s = get_settings()
    docs = s.environment != "production"
    app = FastAPI(
        title="Masar API",
        version="0.1.0",
        description=(
            "Guided plans and funding matches for small businesses in Oman. "
            "Independent platform, not a government service."
        ),
        lifespan=lifespan,
        docs_url="/api/docs" if docs else None,
        redoc_url=None,
        openapi_url="/api/openapi.json" if docs else None,
    )
    errors.install(app)
    app.add_middleware(GuardMiddleware)

    v1 = APIRouter(prefix="/api/v1")
    for r in (
        reference_router,
        funding_router,
        plans_router,
        content_router,
        directory_router,
        search_router,
        identity_router,
        reminders_router,
        admin_router,
    ):
        v1.include_router(r)
    app.include_router(v1)

    @app.get("/healthz", include_in_schema=False)
    async def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/readyz", include_in_schema=False)
    async def readyz() -> dict[str, str]:
        async with get_sessionmaker()() as session:
            await session.execute(text("SELECT 1"))
        return {"status": "ready"}

    @app.get("/metrics", include_in_schema=False)
    async def metrics():  # noqa: ANN202
        return metrics_response()

    return app


app = create_app()
