import logging

from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import SQLAlchemyError

from backend.app.schemas.scanner import (
    ScanRequest,
    ScanResponse
)

from backend.app.services.scanner_service import (
    ScannerService
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/scanner",
    tags=["Website Scanner"]
)


@router.post(
    "/scan",
    response_model=ScanResponse
)
def scan_website(request: ScanRequest):

    try:

        service = ScannerService()

        return service.scan_website(
            url=str(request.url),
            headless=request.headless,
            project_id=request.project_id
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except SQLAlchemyError as error:

        logger.exception(
            "PostgreSQL scan storage failed"
        )

        raise HTTPException(
            status_code=503,
            detail="PostgreSQL scan storage unavailable."
        ) from error

    except Exception as error:

        logger.exception("Website scanning failed")

        raise HTTPException(
            status_code=500,
            detail="Website scanning failed."
        ) from error


@router.get("/reports")
def list_scan_reports():

    try:

        service = ScannerService()

        return service.list_reports()

    except Exception as error:

        logger.exception("Unable to list reports")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve scan reports."
        ) from error


@router.get("/reports/{scan_id}")
def get_scan_report(scan_id: str):

    try:

        service = ScannerService()

        report = service.get_report(scan_id)

        return {
            "success": True,
            "message": "Scan report retrieved.",
            "data": report
        }

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except Exception as error:

        logger.exception("Unable to retrieve report")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve scan report."
        ) from error