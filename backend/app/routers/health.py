from fastapi import APIRouter

from backend.app.config.settings import settings

from backend.app.schemas.common import HealthResponse


router = APIRouter(
    tags=["System Health"]
)


@router.get(
    "/health",
    response_model=HealthResponse
)
def health_check():

    return {
        "status": "healthy",
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT
    }