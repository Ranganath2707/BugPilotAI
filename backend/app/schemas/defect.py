from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator


class FailureAnalysisRequest(BaseModel):

    execution_id: str = Field(
        pattern=r"^EXEC_[A-F0-9]{32}$"
    )


class DefectGenerationRequest(BaseModel):

    analysis_id: str = Field(
        pattern=r"^FA_[A-F0-9]{32}$"
    )

    requirements: str = Field(
        default="",
        max_length=10000
    )

    max_failures: int = Field(
        default=10,
        ge=1,
        le=30
    )

    allow_ai: bool

    @field_validator("allow_ai")
    @classmethod
    def validate_ai_permission(cls, value):

        if not value:
            raise ValueError(
                "AI generation requires explicit permission."
            )

        return value


class ClassificationRequest(BaseModel):

    generation_id: str = Field(
        pattern=r"^DEFGEN_[A-F0-9]{32}$"
    )


class EvidenceRequest(BaseModel):

    classification_id: str = Field(
        pattern=r"^CLASS_[A-F0-9]{32}$"
    )


class DefectImportRequest(BaseModel):

    project_id: int = Field(gt=0)

    evidence_report_id: str = Field(
        pattern=r"^EVR_[A-F0-9]{32}$"
    )


class DefectReviewRequest(BaseModel):

    decision: Literal["APPROVE", "REJECT"]

    reviewer: str = Field(
        min_length=1,
        max_length=100
    )

    comments: str = Field(
        default="",
        max_length=2000
    )


class DefectAssignmentRequest(BaseModel):

    developer: str = Field(
        min_length=1,
        max_length=100
    )

    changed_by: str = Field(
        min_length=1,
        max_length=100
    )


class DefectStatusRequest(BaseModel):

    new_status: Literal[
        "IN_PROGRESS",
        "FIXED",
        "RETEST",
        "REOPENED",
        "CLOSED"
    ]

    changed_by: str = Field(
        min_length=1,
        max_length=100
    )

    comments: str = Field(
        default="",
        max_length=2000
    )


class DefectResponse(BaseModel):

    success: bool = True

    message: str

    data: dict[str, Any]