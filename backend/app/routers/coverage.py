import logging

from fastapi import APIRouter, HTTPException

from backend.app.schemas.ai import (
    CoverageRequest,
    AIGenerationResponse
)

from backend.app.services.coverage_service import CoverageService


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/ai",
    tags=["AI Engine"]
)


@router.post(
    "/coverage",
    response_model=AIGenerationResponse
)
def analyze_coverage(request: CoverageRequest):

    try:

        return CoverageService().analyze_coverage(
            scenario_generation_id=request.scenario_generation_id,
            test_case_generation_id=request.test_case_generation_id
        )

    except FileNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="Required report not found."
        )

    except ValueError:

        raise HTTPException(
            status_code=400,
            detail="Invalid coverage analysis data."
        )

    except Exception:

        logger.error("Coverage analysis failed.")

        raise HTTPException(
            status_code=500,
            detail="Coverage analysis failed."
        )