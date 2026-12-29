
import logging

from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import SQLAlchemyError

from backend.app.schemas.correction import (
    CorrectionRequest,
    CorrectionResponse
)

from backend.app.services.correction_service import (
    CorrectionService
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/review",
    tags=["Human Approval"]
)


@router.post(
    "/correct",
    response_model=CorrectionResponse
)
def correct_test_cases(request: CorrectionRequest):

    try:

        result = CorrectionService().correct_test_cases(
            generation_id=request.generation_id,
            corrected_by=request.corrected_by,
            corrections=[
                item.model_dump()
                for item in request.corrections
            ],
            project_id=request.project_id
        )

        return {
            "success": True,
            "message": "Test cases corrected successfully.",
            "data": result
        }

    except FileNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="Required report not found."
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except SQLAlchemyError:

        logger.exception(
            "Correction database persistence failed."
        )

        raise HTTPException(
            status_code=503,
            detail="Database persistence unavailable."
        )

    except Exception:

        logger.exception("Test case correction failed.")

        raise HTTPException(
            status_code=500,
            detail="Test case correction failed."
        )
