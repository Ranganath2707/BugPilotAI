from typing import Literal

from pydantic import BaseModel, Field, field_validator


class ReviewDecision(BaseModel):

    test_case_id: str = Field(min_length=1, max_length=100)

    decision: Literal[
        "APPROVED",
        "REJECTED",
        "PENDING"
    ]

    comments: str = Field(
        default="",
        max_length=2000
    )


class ReviewRequest(BaseModel):

    project_id: int | None = Field(
        default=None,
        gt=0
    )

    generation_id: str = Field(
        pattern=r"^TCGEN_[A-F0-9]{32}$"
    )

    reviewer: str = Field(
        min_length=1,
        max_length=100
    )

    decisions: list[ReviewDecision] = Field(
        min_length=1,
        max_length=30
    )

    @field_validator("reviewer")
    @classmethod
    def validate_reviewer(cls, value):

        value = value.strip()

        if not value:
            raise ValueError("Reviewer name is required.")

        return value

    @field_validator("decisions")
    @classmethod
    def validate_decisions(cls, value):

        ids = [item.test_case_id for item in value]

        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate test case decisions.")

        return value


class ExportApprovedRequest(BaseModel):

    review_id: str = Field(
        pattern=r"^REV_[A-F0-9]{32}$"
    )


class ReviewResponse(BaseModel):

    success: bool = True

    message: str

    data: dict