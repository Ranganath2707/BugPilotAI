from datetime import datetime

from sqlalchemy import (
    String,
    Integer,
    Float,
    ForeignKey,
    DateTime,
    CheckConstraint,
    func
)

from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import Base


class TestExecution(Base):

    __tablename__ = "test_executions"

    __table_args__ = (
        CheckConstraint(
            "status IN ('RUNNING', 'COMPLETED', 'ERROR')",
            name="ck_execution_status"
        ),

        CheckConstraint(
            "pass_percentage BETWEEN 0 AND 100",
            name="ck_execution_percentage"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    execution_id: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False
    )

    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id"),
        nullable=False,
        index=True
    )

    source_generation_id: Mapped[str | None] = mapped_column(
        String(100)
    )

    source_review_id: Mapped[str | None] = mapped_column(
        String(100)
    )

    status: Mapped[str] = mapped_column(
        String(20),
        server_default="COMPLETED"
    )

    total_test_cases: Mapped[int] = mapped_column(
        Integer,
        default=0
    )

    passed: Mapped[int] = mapped_column(
        Integer,
        default=0
    )

    failed: Mapped[int] = mapped_column(
        Integer,
        default=0
    )

    errors: Mapped[int] = mapped_column(
        Integer,
        default=0
    )

    pass_percentage: Mapped[float] = mapped_column(
        Float,
        default=0.0
    )

    duration_seconds: Mapped[float] = mapped_column(
        Float,
        default=0.0
    )

    execution_data: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )