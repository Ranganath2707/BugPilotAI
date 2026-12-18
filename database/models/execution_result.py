from datetime import datetime

from sqlalchemy import (
    String,
    Text,
    Float,
    Integer,
    ForeignKey,
    DateTime,
    UniqueConstraint,
    CheckConstraint,
    func
)

from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import Base


class ExecutionResult(Base):

    __tablename__ = "execution_results"

    __table_args__ = (
        UniqueConstraint(
            "execution_id",
            "external_test_case_id",
            name="uq_execution_test_case"
        ),

        CheckConstraint(
            "status IN ('PASS', 'FAIL', 'ERROR', 'NOT_EXECUTED')",
            name="ck_execution_result_status"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    execution_id: Mapped[int] = mapped_column(
        ForeignKey("test_executions.id"),
        nullable=False,
        index=True
    )

    test_case_id: Mapped[int | None] = mapped_column(
        ForeignKey("test_cases.id"),
        nullable=True,
        index=True
    )

    external_test_case_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    scenario: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    expected_result: Mapped[str | None] = mapped_column(
        Text
    )

    actual_result: Mapped[str | None] = mapped_column(
        Text
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    duration_seconds: Mapped[float] = mapped_column(
        Float,
        default=0.0
    )

    failed_step: Mapped[int | None] = mapped_column(
        Integer
    )

    failed_action: Mapped[str | None] = mapped_column(
        String(100)
    )

    error_message: Mapped[str | None] = mapped_column(
        Text
    )

    screenshot_path: Mapped[str | None] = mapped_column(
        Text
    )

    result_data: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )