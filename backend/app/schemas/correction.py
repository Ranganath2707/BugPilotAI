
from pydantic import BaseModel, Field


class TestCaseCorrection(BaseModel):

    test_case_id: str = Field(
        min_length=1,
        max_length=100
    )

    steps: list[dict[str, str]] = Field(
        min_length=1,
        max_length=50
    )

    manual_steps: list[str] = Field(
        min_length=1,
        max_length=50
    )

    test_data: dict[str, str]

    expected_result: str = Field(
        min_length=1,
        max_length=3000
    )

    correction_reason: str = Field(
        min_length=1,
        max_length=2000
    )


class CorrectionRequest(BaseModel):

    project_id: int | None = Field(
        default=None,
        gt=0
    )

    generation_id: str = Field(
        pattern=r"^TCGEN_[A-F0-9]{32}$"
    )

    corrected_by: str = Field(
        min_length=1,
        max_length=100
    )

    corrections: list[TestCaseCorrection] = Field(
        min_length=1,
        max_length=30
    )


class CorrectionResponse(BaseModel):

    success: bool = True

    message: str

    data: dict
