import logging

from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import SQLAlchemyError

from backend.app.schemas.ai import (
    PreprocessRequest,
    ScenarioRequest,
    TestCaseRequest,
    TestDataRequest,
    AIGenerationResponse
)

from backend.app.services.ai_service import AIService


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/ai",
    tags=["AI Engine"]
)


@router.post(
    "/preprocess",
    response_model=AIGenerationResponse
)
def preprocess_scan(request: PreprocessRequest):

    try:

        return AIService().preprocess_scan(
            request.scan_id
        )

    except FileNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="Scan report not found."
        )

    except ValueError:

        raise HTTPException(
            status_code=400,
            detail="Invalid scan data."
        )

    except Exception:

        logger.error("Scan preprocessing failed.")

        raise HTTPException(
            status_code=500,
            detail="Scan preprocessing failed."
        )


@router.post(
    "/scenarios",
    response_model=AIGenerationResponse
)
def generate_scenarios(request: ScenarioRequest):

    try:

        return AIService().generate_scenarios(
            scan_id=request.scan_id,
            requirements=request.requirements,
            max_scenarios=request.max_scenarios,
            allow_ai=request.allow_ai,
            project_id=request.project_id
        )

    except FileNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="Scan report not found."
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except SQLAlchemyError as error:

        logger.exception(
            "PostgreSQL scenario storage failed."
        )

        raise HTTPException(
            status_code=503,
            detail="PostgreSQL scenario storage unavailable."
        ) from error

    except Exception:

        logger.exception("AI scenario generation failed.")

        raise HTTPException(
            status_code=500,
            detail="AI scenario generation failed."
        )


@router.post(
    "/test-cases",
    response_model=AIGenerationResponse
)
def generate_test_cases(request: TestCaseRequest):

    try:

        return AIService().generate_test_cases(
            scan_id=request.scan_id,
            scenario_generation_id=request.scenario_generation_id,
            requirements=request.requirements,
            max_cases=request.max_cases,
            extra_locators=request.extra_locators,
            test_data_generation_id=request.test_data_generation_id,
            allow_ai=request.allow_ai,
            project_id=request.project_id
        )

    except FileNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="Required report not found."
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except SQLAlchemyError as error:

        logger.exception(
            "PostgreSQL test case storage failed."
        )

        raise HTTPException(
            status_code=503,
            detail="PostgreSQL test case storage unavailable."
        ) from error

    except Exception:

        logger.error("AI test case generation failed.")

        raise HTTPException(
            status_code=500,
            detail="AI test case generation failed."
        )


@router.post(
    "/test-data",
    response_model=AIGenerationResponse
)
def generate_test_data(request: TestDataRequest):

    try:

        return AIService().generate_test_data(
            scan_id=request.scan_id
        )

    except FileNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="Scan report not found."
        )

    except ValueError:

        raise HTTPException(
            status_code=400,
            detail="Invalid test data request."
        )

    except Exception:

        logger.error("Test data generation failed.")

        raise HTTPException(
            status_code=500,
            detail="Test data generation failed."
        )