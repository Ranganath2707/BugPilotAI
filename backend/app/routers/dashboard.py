from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import SQLAlchemyError

from backend.app.schemas.dashboard import DashboardResponse

from database.repositories.dashboard_repository import (
    DashboardRepository
)


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)

repository = DashboardRepository()


@router.get(
    "/stats",
    response_model=DashboardResponse
)
def get_dashboard_statistics():

    try:

        return {
            "success": True,
            "message": "Dashboard statistics retrieved successfully",
            "data": repository.get_dashboard_statistics()
        }

    except SQLAlchemyError:

        raise HTTPException(
            status_code=503,
            detail="Database statistics unavailable."
        )