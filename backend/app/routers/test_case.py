
import logging
from typing import Literal

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError

from database.repositories.test_case_repository import (
    TestCaseRepository
)

from backend.app.schemas.test_case import (
    TestCaseListResponse,
    TestCaseDetail,
    TestCaseStatistics
)


router = APIRouter(
    prefix="/test-cases",
    tags=["Test Case Management"]
)

repository = TestCaseRepository()

logger = logging.getLogger(__name__)


# List, search and filter test cases

@router.get(
    "",
    response_model=TestCaseListResponse
)
def get_test_cases(
    project_id: int | None = Query(None, gt=0),
    generation_id: str | None = Query(None, max_length=100),
    search: str | None = Query(None, max_length=200),
    priority: Literal[
        "High", "Medium", "Low"
    ] | None = None,
    test_type: Literal[
        "Positive", "Negative"
    ] | None = None,
    approval_status: Literal[
        "PENDING", "APPROVED", "REJECTED"
    ] | None = None,
    automation_supported: bool | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100)
):

    try:

        return repository.get_test_cases(
            project_id=project_id,
            generation_id=generation_id,
            search=search,
            priority=priority,
            test_type=test_type,
            approval_status=approval_status,
            automation_supported=automation_supported,
            page=page,
            page_size=page_size
        )

    except SQLAlchemyError:

        logger.exception("Unable to retrieve test cases")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve test cases."
        )


# Test case dashboard statistics

@router.get(
    "/stats",
    response_model=TestCaseStatistics
)
def get_test_case_statistics(
    project_id: int | None = Query(None, gt=0),
    generation_id: str | None = Query(None, max_length=100)
):

    try:

        return repository.get_statistics(
            project_id=project_id,
            generation_id=generation_id
        )

    except SQLAlchemyError:

        logger.exception("Unable to retrieve statistics")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve test case statistics."
        )


# Individual test case details

@router.get(
    "/{case_id}",
    response_model=TestCaseDetail
)
def get_test_case(case_id: int):

    if case_id <= 0:

        raise HTTPException(
            status_code=422,
            detail="Invalid test case ID."
        )

    try:

        result = repository.get_test_case(case_id)

        if result is None:

            raise HTTPException(
                status_code=404,
                detail="Test case not found."
            )

        return result

    except SQLAlchemyError:

        logger.exception("Unable to retrieve test case")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve test case details."
        )
