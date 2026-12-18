from typing import Any

from pydantic import BaseModel


class DashboardResponse(BaseModel):

    success: bool
    message: str
    data: dict[str, Any]