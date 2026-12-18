from datetime import datetime

from sqlalchemy import (
    String,
    Text,
    ForeignKey,
    DateTime,
    CheckConstraint,
    func
)

from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import Base


class Defect(Base):

    __tablename__ = "defects"

    __table_args__ = (
        CheckConstraint(
            "status IN ("
            "'PENDING_REVIEW', 'NEW', 'REJECTED', "
            "'ASSIGNED', 'IN_PROGRESS', 'FIXED', "
            "'RETEST', 'REOPENED', 'CLOSED')",
            name="ck_defect_status"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    defect_id: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False
    )

    source_failure_id: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False
    )

    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id"),
        nullable=False,
        index=True
    )

    execution_result_id: Mapped[int | None] = mapped_column(
        ForeignKey("execution_results.id"),
        nullable=True,
        index=True
    )

    external_test_case_id: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    title: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    description: Mapped[str | None] = mapped_column(Text)

    severity: Mapped[str] = mapped_column(
        String(30), server_default="Undetermined"
    )

    priority: Mapped[str] = mapped_column(
        String(30), server_default="Undetermined"
    )

    issue_type: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30), server_default="PENDING_REVIEW"
    )

    assigned_to: Mapped[str | None] = mapped_column(
        String(150)
    )

    reviewed_by: Mapped[str | None] = mapped_column(
        String(150)
    )

    review_comments: Mapped[str | None] = mapped_column(Text)

    defect_data: Mapped[dict] = mapped_column(
        JSONB, nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )