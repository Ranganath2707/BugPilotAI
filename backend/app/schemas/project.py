from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl, ConfigDict


class ProjectCreate(BaseModel):

    project_name: str = Field(
        min_length=3,
        max_length=150
    )

    website_url: HttpUrl

    description: str | None = None


class ProjectUpdate(BaseModel):

    description: str | None = None

    status: Literal[
        "ACTIVE",
        "INACTIVE",
        "ARCHIVED"
    ] | None = None


class ProjectResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    project_name: str
    website_url: str
    description: str | None
    status: str
    created_at: datetime
    updated_at: datetime