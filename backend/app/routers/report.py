from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from backend.app.schemas.report import (
    ExcelReportRequest,
    PDFReportRequest,
    RTMReportRequest,
    ReportResponse
)

from backend.app.services.report_service import ReportService


router = APIRouter(
    prefix="/reports",
    tags=["Report Management"]
)

report_service = ReportService()


# Excel Report API

@router.post(
    "/excel",
    response_model=ReportResponse
)
def generate_excel_report(request: ExcelReportRequest):

    try:

        return report_service.generate_excel_report(
            scenario_generation_id=request.scenario_generation_id,
            test_case_generation_id=request.test_case_generation_id,
            execution_id=request.execution_id
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# PDF Report API

@router.post(
    "/pdf",
    response_model=ReportResponse
)
def generate_pdf_report(request: PDFReportRequest):

    try:

        return report_service.generate_pdf_report(
            execution_id=request.execution_id
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# RTM Report API

@router.post(
    "/rtm",
    response_model=ReportResponse
)
def generate_rtm_report(request: RTMReportRequest):

    try:

        return report_service.generate_rtm_report(
            execution_ids=request.execution_ids
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
# Report Download API

@router.get("/download/{report_type}/{filename}")
def download_report(report_type: str, filename: str):

    try:

        report = report_service.get_download_file(
            report_type=report_type,
            filename=filename
        )

        return FileResponse(
            path=report["file_path"],
            filename=report["filename"],
            media_type=report["media_type"]
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=404,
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
            detail="Unable to download report."
        )