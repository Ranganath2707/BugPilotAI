
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class TestCaseSummary(BaseModel):

    id: int

    test_case_id: str

    generation_id: str

    scenario_id: str

    scenario_title: str

    scenario_generation_id: str

    project_id: int

    project_name: str

    scan_id: str

    website_url: str

    title: str

    test_type: Literal["Positive", "Negative"]

    priority: Literal["High", "Medium", "Low"]

    technique: str | None = None

    automation_supported: bool

    approval_status: Literal[
        "PENDING",
        "APPROVED",
        "REJECTED"
    ]

    requires_review: bool

    created_at: datetime


class TestCaseDetail(TestCaseSummary):

    preconditions: list[str] = Field(
        default_factory=list
    )

    test_data: dict[str, Any] = Field(
        default_factory=dict
    )

    manual_steps: list[str] = Field(
        default_factory=list
    )

    automation_steps: list[dict[str, Any]] = Field(
        default_factory=list
    )

    expected_result: str

    scenario_description: str | None = None

    expected_behavior: str

    reviewed_by: str | None = None

    review_comments: str | None = None

    reviewed_at: datetime | None = None


class TestCaseListResponse(BaseModel):

    items: list[TestCaseSummary]

    total: int = Field(ge=0)

    page: int = Field(ge=1)

    page_size: int = Field(ge=1, le=100)

    total_pages: int = Field(ge=0)

    has_next: bool

    has_previous: bool


class TestCaseStatistics(BaseModel):

    total_test_cases: int = Field(ge=0)

    automation_ready: int = Field(ge=0)

    manual_only: int = Field(ge=0)

    pending_review: int = Field(ge=0)

    approved: int = Field(ge=0)

    rejected: int = Field(ge=0)

    positive: int = Field(ge=0)

    negative: int = Field(ge=0)

    high_priority: int = Field(ge=0)

    medium_priority: int = Field(ge=0)

    low_priority: int = Field(ge=0)

    automation_percentage: float = Field(
        ge=0,
        le=100
    )
