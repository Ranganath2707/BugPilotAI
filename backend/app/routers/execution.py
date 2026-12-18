
import logging

from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import SQLAlchemyError

from backend.app.schemas.execution import (
    ExecutionRequest,
    ExecutionResponse,
    ExecutionImportRequest
)

from backend.app.services.execution_service import (
    ExecutionService
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/execution",
    tags=["Automated Test Execution"]
)


# ----------------------------------------
# Execute approved test cases
# ----------------------------------------

@router.post(
    "/run",
    response_model=ExecutionResponse
)
def execute_tests(request: ExecutionRequest):

    try:

        service = ExecutionService()

        return service.execute_tests(
            review_id=request.review_id,
            headless=request.headless,
            project_id=request.project_id
        )

    except FileNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="Approved report not found."
        )

    except PermissionError as error:

        raise HTTPException(
            status_code=403,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except SQLAlchemyError:

        logger.exception(
            "PostgreSQL execution operation failed."
        )

        raise HTTPException(
            status_code=503,
            detail="Database operation failed. "
                   "Check existing execution reports "
                   "before retrying."
        )

    except RuntimeError as error:

        if str(error) == "Another execution is already running.":

            raise HTTPException(
                status_code=409,
                detail=str(error)
            )

        logger.exception("Execution runtime error.")

        raise HTTPException(
            status_code=500,
            detail="Test execution failed."
        )

    except Exception:

        logger.exception("Test execution failed.")

        raise HTTPException(
            status_code=500,
            detail="Test execution failed."
        )


# ----------------------------------------
# List execution reports
# ----------------------------------------

@router.get(
    "/reports",
    response_model=ExecutionResponse
)
def list_execution_reports():

    try:

        return ExecutionService().list_reports()

    except Exception:

        logger.exception(
            "Unable to retrieve execution reports."
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve reports."
        )


# ----------------------------------------
# Retrieve individual execution report
# ----------------------------------------

@router.get(
    "/reports/{execution_id}",
    response_model=ExecutionResponse
)
def get_execution_report(execution_id: str):

    try:

        return ExecutionService().get_report(
            execution_id
        )

    except FileNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="Execution report not found."
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        logger.exception(
            "Unable to retrieve execution report."
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve report."
        )


# ----------------------------------------
# Import CLI execution report
# ----------------------------------------

@router.post(
    "/import",
    response_model=ExecutionResponse
)
def import_execution_report(
    request: ExecutionImportRequest
):

    try:

        return ExecutionService().import_cli_report(
            report_filename=request.report_filename
        )

    except FileNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="CLI execution report not found."
        )

    except PermissionError as error:

        raise HTTPException(
            status_code=403,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        logger.exception(
            "Unable to import CLI execution report."
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to import execution report."
        )
