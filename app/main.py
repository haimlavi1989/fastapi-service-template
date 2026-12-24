"""FastAPI application entrypoint."""

import logging

from fastapi import FastAPI

from app.api.error_handlers import register_error_handlers
from app.api.routers.health import router as health_router
from app.api.routers.projects import router as projects_router
from app.api.routers.tasks import router as tasks_router
from app.core.config import get_settings


def configure_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)

    application = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )
    register_error_handlers(application)
    application.include_router(health_router)
    application.include_router(projects_router)
    application.include_router(tasks_router)
    return application


app = create_app()
