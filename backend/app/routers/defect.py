from fastapi import APIRouter, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError

from backend.app.schemas.defect import (
    FailureAnalysisRequest,
    DefectGenerationRequest,
    ClassificationRequest,
    EvidenceRequest,
    DefectImportRequest,
    DefectReviewRequest,
    DefectAssignmentRequest,
    DefectStatusRequest,
    DefectResponse
)

from backend.app.services.defect_service import DefectService


router = APIRouter(
    prefix="/defects",
    tags=["Defect Management"]
)


# -----------------------------------------
# FAILURE ANALYSIS
# -----------------------------------------

@router.post("/analyze", response_model=DefectResponse)
def analyze_failures(request: FailureAnalysisRequest):

    try:
        return DefectService().analyze_failures(
            execution_id=request.execution_id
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
            detail="Failure analysis failed."
        )


@router.get(
    "/analysis/{analysis_id}",
    response_model=DefectResponse
)
def get_failure_report(analysis_id: str):

    try:
        return DefectService().get_failure_report(
            analysis_id
        )

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Failure report not found."
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve failure report."
        )


# -----------------------------------------
# AI DEFECT GENERATION
# -----------------------------------------

@router.post("/generate", response_model=DefectResponse)
def generate_defects(request: DefectGenerationRequest):

    try:
        return DefectService().generate_defects(
            analysis_id=request.analysis_id,
            requirements=request.requirements,
            max_failures=request.max_failures,
            allow_ai=request.allow_ai
        )

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Failure analysis report not found."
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
            detail="AI defect generation failed."
        )


@router.get(
    "/generated/{generation_id}",
    response_model=DefectResponse
)
def get_generated_defects(generation_id: str):

    try:
        return DefectService().get_defect_generation_report(
            generation_id
        )

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Defect generation report not found."
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve generated defects."
        )


# -----------------------------------------
# SEVERITY CLASSIFICATION
# -----------------------------------------

@router.post("/classify", response_model=DefectResponse)
def classify_defects(request: ClassificationRequest):

    try:
        return DefectService().classify_defects(
            generation_id=request.generation_id
        )

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Defect generation report not found."
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Defect classification failed."
        )


@router.get(
    "/classified/{classification_id}",
    response_model=DefectResponse
)
def get_classified_defects(classification_id: str):

    try:
        return DefectService().get_classification_report(
            classification_id
        )

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Classification report not found."
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve classification report."
        )


# -----------------------------------------
# EVIDENCE MANAGEMENT
# -----------------------------------------

@router.post("/evidence", response_model=DefectResponse)
def manage_evidence(request: EvidenceRequest):

    try:
        return DefectService().manage_evidence(
            classification_id=request.classification_id
        )

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Classification report not found."
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Evidence processing failed."
        )


@router.get(
    "/evidence/{evidence_report_id}",
    response_model=DefectResponse
)
def get_evidence_report(evidence_report_id: str):

    try:
        return DefectService().get_evidence_report(
            evidence_report_id
        )

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Evidence report not found."
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve evidence report."
        )


# -----------------------------------------
# DATABASE INTEGRATION
# -----------------------------------------

@router.post("/import", response_model=DefectResponse)
def import_defects(request: DefectImportRequest):

    try:
        return DefectService().import_defects(
            evidence_report_id=request.evidence_report_id,
            project_id=request.project_id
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

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="PostgreSQL database unavailable."
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Defect database import failed."
        )


@router.get("", response_model=DefectResponse)
def list_defects(
    status: str | None = Query(default=None),
    severity: str | None = Query(default=None),
    priority: str | None = Query(default=None),
    search: str | None = Query(default=None),
    project_id: int | None = Query(default=None, gt=0)
):

    try:
        return DefectService().list_defects(
            status=status,
            severity=severity,
            priority=priority,
            search=search,
            project_id=project_id
        )

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="PostgreSQL database unavailable."
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve defects."
        )


# -----------------------------------------
# DEFECT STATISTICS
# -----------------------------------------

@router.get("/stats", response_model=DefectResponse)
def get_defect_statistics(
    project_id: int | None = Query(default=None, gt=0)
):

    try:
        return DefectService().get_defect_statistics(
            project_id=project_id
        )

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="PostgreSQL database unavailable."
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve defect statistics."
        )


# -----------------------------------------
# INDIVIDUAL DEFECT DETAILS
# -----------------------------------------

@router.get("/{defect_id}", response_model=DefectResponse)
def get_defect_details(defect_id: str):

    try:
        return DefectService().get_defect_details(
            defect_id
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

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="PostgreSQL database unavailable."
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve defect details."
        )


# -----------------------------------------
# HUMAN DEFECT REVIEW
# -----------------------------------------

@router.post(
    "/{defect_id}/review",
    response_model=DefectResponse
)
def review_defect(
    defect_id: str,
    request: DefectReviewRequest
):

    try:
        return DefectService().review_defect(
            defect_id=defect_id,
            decision=request.decision,
            reviewer=request.reviewer,
            comments=request.comments
        )

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except (ValueError, PermissionError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="PostgreSQL database unavailable."
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Defect review failed."
        )


# -----------------------------------------
# DEVELOPER ASSIGNMENT
# -----------------------------------------

@router.post(
    "/{defect_id}/assign",
    response_model=DefectResponse
)
def assign_defect(
    defect_id: str,
    request: DefectAssignmentRequest
):

    try:
        return DefectService().assign_defect(
            defect_id=defect_id,
            developer=request.developer,
            changed_by=request.changed_by
        )

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except (ValueError, PermissionError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="PostgreSQL database unavailable."
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Defect assignment failed."
        )


# -----------------------------------------
# DEFECT STATUS MANAGEMENT
# -----------------------------------------

@router.patch(
    "/{defect_id}/status",
    response_model=DefectResponse
)
def update_defect_status(
    defect_id: str,
    request: DefectStatusRequest
):

    try:
        return DefectService().update_defect_status(
            defect_id=defect_id,
            new_status=request.new_status,
            changed_by=request.changed_by,
            comments=request.comments
        )

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except (ValueError, PermissionError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="PostgreSQL database unavailable."
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Defect status update failed."
        )


# -----------------------------------------
# DEFECT AUDIT HISTORY
# -----------------------------------------

@router.get(
    "/{defect_id}/history",
    response_model=DefectResponse
)
def get_defect_history(defect_id: str):

    try:
        return DefectService().get_defect_history(
            defect_id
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

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="PostgreSQL database unavailable."
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve defect history."
        )