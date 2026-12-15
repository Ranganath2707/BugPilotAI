from typing import Any, Literal

from pydantic import BaseModel, Field


class APIResponse(BaseModel):

    success: bool = True

    message: str

    data: Any = None


class ErrorResponse(BaseModel):

    success: bool = False

    message: str

    error: str | None = None


class HealthResponse(BaseModel):

    status: Literal["healthy"]

    application: str

    version: str

    environment: str


class PaginationParams(BaseModel):

    page: int = Field(default=1, ge=1)

    limit: int = Field(default=20, ge=1, le=100)