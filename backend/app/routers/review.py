import logging

from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import SQLAlchemyError

from backend.app.schemas.review import (
    ReviewRequest,
    ExportApprovedRequest,
    ReviewResponse
)

from backend.app.services.review_service import ReviewService


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/review",
    tags=["Human Approval"]
)


@router.get(
    "/test-cases/{generation_id}",
    response_model=ReviewResponse
)
def get_test_cases(generation_id: str):

    try:

        result = ReviewService().get_test_cases(
            generation_id
        )

        return {
            "success": True,
            "message": "Test cases retrieved successfully.",
            "data": result
        }

    except FileNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="Test case report not found."
        )

    except ValueError:

        raise HTTPException(
            status_code=400,
            detail="Invalid generation ID."
        )

    except Exception:

        logger.exception("Test case retrieval failed.")

        raise HTTPException(
            status_code=500,
            detail="Test case retrieval failed."
        )


@router.post(
    "/submit",
    response_model=ReviewResponse
)
def submit_review(request: ReviewRequest):

    try:

        result = ReviewService().submit_review(
            generation_id=request.generation_id,
            reviewer=request.reviewer,
            decisions=[
                item.model_dump()
                for item in request.decisions
            ],
            project_id=request.project_id
        )

        return {
            "success": True,
            "message": "Review submitted successfully.",
            "data": result
        }

    except FileNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="Test case report not found."
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except SQLAlchemyError:

        logger.exception(
            "PostgreSQL review synchronization failed."
        )

        raise HTTPException(
            status_code=503,
            detail="Database synchronization unavailable."
        )

    except Exception:

        logger.exception("Review submission failed.")

        raise HTTPException(
            status_code=500,
            detail="Review submission failed."
        )


@router.post(
    "/export",
    response_model=ReviewResponse
)
def export_approved_cases(request: ExportApprovedRequest):

    try:

        result = ReviewService().export_approved_cases(
            request.review_id
        )

        return {
            "success": True,
            "message": "Approved test cases exported.",
            "data": result
        }

    except FileNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="Review report not found."
        )

    except (ValueError, PermissionError):

        raise HTTPException(
            status_code=400,
            detail="No eligible cases or approval validation failed."
        )

    except Exception:

        logger.exception("Approved case export failed.")

        raise HTTPException(
            status_code=500,
            detail="Approved case export failed."
        )