from typing import Any

from pydantic import BaseModel, Field


class ExecutionRequest(BaseModel):

    project_id: int | None = Field(
        default=None,
        gt=0
    )

    review_id: str = Field(
        pattern=r"^REV_[A-F0-9]{32}$"
    )

    headless: bool = True


class ExecutionSummary(BaseModel):

    total_test_cases: int
    passed: int
    failed: int
    errors: int
    pass_percentage: float
    total_duration_seconds: float


class ExecutionResponse(BaseModel):

    success: bool = True
    message: str
    data: dict[str, Any]


class ExecutionImportRequest(BaseModel):

    report_filename: str = Field(
        pattern=r"^execution_report_\d{8}_\d{6}_\d{6}\.json$"
    )