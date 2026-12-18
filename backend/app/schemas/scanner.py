from pydantic import (
    BaseModel,
    HttpUrl,
    Field,
    field_validator
)


ALLOWED_SCAN_URLS = {
    "http://127.0.0.1:8000/registration.html",
    "https://www.saucedemo.com/"
}


class ScanRequest(BaseModel):

    project_id: int | None = Field(
        default=None,
        gt=0,
        description="Project ID for PostgreSQL storage."
    )

    url: HttpUrl

    headless: bool = True

    authorized: bool = Field(
        ...,
        description=(
            "Confirm that you have permission "
            "to scan this website."
        )
    )

    @field_validator("url")
    @classmethod
    def validate_url(cls, value):

        if str(value) not in ALLOWED_SCAN_URLS:

            raise ValueError(
                "Only approved demo websites "
                "are currently supported."
            )

        return value

    @field_validator("authorized")
    @classmethod
    def validate_authorization(cls, value):

        if not value:

            raise ValueError(
                "Website scanning requires authorization."
            )

        return value


class ScanSummary(BaseModel):

    total_elements: int = 0
    valid_locators: int = 0
    invalid_locators: int = 0
    visible_elements: int = 0
    enabled_elements: int = 0
    required_fields: int = 0
    total_forms: int = 0
    locator_coverage_percentage: float = 0.0


class ScanResponse(BaseModel):

    success: bool = True

    message: str

    scan_id: str

    website_url: str

    page_title: str

    summary: ScanSummary

    report_file: str

    project_id: int | None = None

    database_status: str = "NOT_REQUESTED"