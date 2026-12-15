from typing import Any

from pydantic import BaseModel, Field


class ExcelReportRequest(BaseModel):

    scenario_generation_id: str = Field(
        pattern=r"^GEN_[A-F0-9]{32}$"
    )

    test_case_generation_id: str = Field(
        pattern=r"^TCGEN_[A-F0-9]{32}$"
    )

    execution_id: str = Field(
        pattern=r"^EXEC_[A-F0-9]{32}$"
    )


class PDFReportRequest(BaseModel):

    execution_id: str = Field(
        pattern=r"^EXEC_[A-F0-9]{32}$"
    )


class RTMReportRequest(BaseModel):

    execution_ids: list[str] = Field(
        min_length=1,
        max_length=20
    )


class ReportResponse(BaseModel):

    success: bool

    message: str

    data: dict[str, Any]