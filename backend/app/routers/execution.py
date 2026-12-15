from fastapi import APIRouter, HTTPException
from backend.app.schemas.execution import ExecutionImportRequest
from backend.app.schemas.execution import (
    ExecutionRequest,
    ExecutionResponse
)

from backend.app.services.execution_service import (
    ExecutionService
)


router = APIRouter(
    prefix="/execution",
    tags=["Automated Test Execution"]
)


@router.post(
    "/run",
    response_model=ExecutionResponse
)
def execute_tests(request: ExecutionRequest):

    try:

        service = ExecutionService()

        return service.execute_tests(
            review_id=request.review_id,
            headless=request.headless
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

    except RuntimeError as error:

        if str(error) == "Another execution is already running.":
            raise HTTPException(
                status_code=409,
                detail=str(error)
            )

        raise HTTPException(
            status_code=500,
            detail="Test execution failed."
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Test execution failed."
        )


@router.get(
    "/reports",
    response_model=ExecutionResponse
)
def list_execution_reports():

    try:

        return ExecutionService().list_reports()

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve reports."
        )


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
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve report."
        )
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
        raise HTTPException(
            status_code=500,
            detail="Unable to import execution report."
        )