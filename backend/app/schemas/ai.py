from pydantic import BaseModel, Field, field_validator


class PreprocessRequest(BaseModel):

    scan_id: str = Field(
        pattern=r"^SCAN_[A-F0-9]{32}$"
    )


class ScenarioRequest(PreprocessRequest):

    project_id: int | None = Field(
        default=None,
        gt=0,
        description="Project ID for PostgreSQL storage."
    )

    requirements: str = Field(
        default="",
        max_length=10000
    )

    max_scenarios: int = Field(
        default=15,
        ge=1,
        le=50
    )

    allow_ai: bool

    @field_validator("allow_ai")
    @classmethod
    def validate_ai_permission(cls, value):

        if not value:
            raise ValueError(
                "Permission is required to send data to Gemini AI."
            )

        return value


class TestCaseRequest(ScenarioRequest):

    scenario_generation_id: str = Field(
        pattern=r"^GEN_[A-F0-9]{32}$"
    )

    max_cases: int = Field(
        default=10,
        ge=1,
        le=30
    )

    extra_locators: list[str] = Field(
        default_factory=list,
        max_length=20
    )

    test_data_generation_id: str | None = Field(
        default=None,
        pattern=r"^TDGEN_[A-F0-9]{32}$"
    )


class TestDataRequest(PreprocessRequest):

    pass


class CoverageRequest(BaseModel):

    scenario_generation_id: str = Field(
        pattern=r"^GEN_[A-F0-9]{32}$"
    )

    test_case_generation_id: str = Field(
        pattern=r"^TCGEN_[A-F0-9]{32}$"
    )


class AIGenerationResponse(BaseModel):

    success: bool = True

    message: str

    data: dict