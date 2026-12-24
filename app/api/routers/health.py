"""Health check endpoint."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import get_health_service
from app.schemas.health import HealthOut
from app.services.health import HealthService

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthOut)
def health_check(
    service: Annotated[HealthService, Depends(get_health_service)],
) -> HealthOut:
    return service.check_health()
