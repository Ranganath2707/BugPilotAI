from datetime import datetime

from sqlalchemy import (
    String,
    Integer,
    ForeignKey,
    DateTime,
    func
)

from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import Base


class WebsiteScan(Base):

    __tablename__ = "website_scans"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    scan_id: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False
    )

    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id"),
        nullable=False,
        index=True
    )

    website_url: Mapped[str] = mapped_column(
        String(2048),
        nullable=False
    )

    page_title: Mapped[str | None] = mapped_column(
        String(500)
    )

    total_elements: Mapped[int] = mapped_column(
        Integer,
        default=0
    )

    scan_data: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )