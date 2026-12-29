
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

# List approved reports eligible for execution

@router.get(
    "/approved-reports",
    response_model=ExecutionResponse
)
def list_approved_reports(project_id: int):

    from pathlib import Path
    import re

    if project_id <= 0:

        raise HTTPException(
            status_code=422,
            detail="Invalid project ID."
        )

    try:

        service = ExecutionService()

        approved_reports = []
        skipped_reports = 0

        approved_dir = Path("approved_test_cases")

        files = sorted(
            approved_dir.glob("REV_*_approved.json"),
            key=lambda path: path.stat().st_mtime,
            reverse=True
        )

        for path in files:

            review_id = path.name.removesuffix(
                "_approved.json"
            )

            if not re.fullmatch(
                r"REV_[A-F0-9]{32}",
                review_id
            ):
                continue

            try:

                _, report = service.get_approved_report(
                    review_id
                )

                service.execution_repository.validate_approved_execution(
                    project_id=project_id,
                    approved_report=report
                )

                approved_reports.append({

                    "review_id": review_id,

                    "project_id": project_id,

                    "generation_id": report.get(
                        "source_generation_id"
                    ),

                    "application_name": report.get(
                        "application_name"
                    ),

                    "reviewed_by": report.get(
                        "reviewed_by"
                    ),

                    "exported_at": report.get(
                        "exported_at"
                    ),

                    "base_url": report.get(
                        "base_url"
                    ),

                    "total_test_cases": len(
                        report["test_cases"]
                    ),

                })

            except (
                FileNotFoundError,
                ValueError,
                PermissionError
            ):

                skipped_reports += 1
                continue

        return {

            "success": True,

            "message": "Approved reports retrieved.",

            "data": {

                "total_reports": len(approved_reports),

                "skipped_reports": skipped_reports,

                "reports": approved_reports

            }

        }

    except SQLAlchemyError:

        logger.exception(
            "Approved report database validation failed."
        )

        raise HTTPException(
            status_code=503,
            detail="Database validation unavailable."
        )

    except Exception:

        logger.exception(
            "Approved report retrieval failed."
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve approved reports."
        )

# Retrieve screenshot evidence for an execution result

@router.get(
    "/reports/{execution_id}/screenshots/{result_index}"
)
def get_execution_screenshot(
    execution_id: str,
    result_index: int
):

    from pathlib import Path
    from fastapi.responses import FileResponse

    try:

        report = ExecutionService().get_report(
            execution_id
        )["data"]

        results = report.get("test_results", [])

        if not 0 <= result_index < len(results):

            raise HTTPException(
                status_code=404,
                detail="Test result not found."
            )

        screenshot_path = results[
            result_index
        ].get("screenshot_path")

        if not screenshot_path:

            raise HTTPException(
                status_code=404,
                detail="Screenshot not available."
            )

        allowed_directory = Path(
            "screenshots"
        ).resolve()

        file_path = Path(
            screenshot_path
        ).resolve()

        if (
            not file_path.is_relative_to(
                allowed_directory
            )
            or file_path.suffix.lower() != ".png"
        ):

            raise HTTPException(
                status_code=403,
                detail="Screenshot location is not allowed."
            )

        if not file_path.is_file():

            raise HTTPException(
                status_code=404,
                detail="Screenshot file not found."
            )

        return FileResponse(
            path=file_path,
            media_type="image/png"
        )

    except HTTPException:

        raise

    except FileNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="Execution report not found."
        )

    except ValueError:

        raise HTTPException(
            status_code=400,
            detail="Invalid execution ID."
        )

    except Exception:

        logger.exception(
            "Screenshot retrieval failed."
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve screenshot."
        )
