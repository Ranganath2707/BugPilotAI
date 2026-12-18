from datetime import datetime

from sqlalchemy import (
    String,
    Text,
    Boolean,
    ForeignKey,
    DateTime,
    UniqueConstraint,
    CheckConstraint,
    func
)

from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import Base


class TestCase(Base):

    __tablename__ = "test_cases"

    __table_args__ = (
        UniqueConstraint(
            "generation_id",
            "test_case_id",
            name="uq_test_case_generation"
        ),

        CheckConstraint(
            "approval_status IN "
            "('PENDING', 'APPROVED', 'REJECTED')",
            name="ck_test_case_approval"
        ),

        CheckConstraint(
            "test_type IN ('Positive', 'Negative')",
            name="ck_test_case_type"
        ),

        CheckConstraint(
            "priority IN ('High', 'Medium', 'Low')",
            name="ck_test_case_priority"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    scenario_id: Mapped[int] = mapped_column(
        ForeignKey("test_scenarios.id"),
        nullable=False,
        index=True
    )

    generation_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    test_case_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    title: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    test_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    priority: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    technique: Mapped[str | None] = mapped_column(
        String(150)
    )

    preconditions: Mapped[list] = mapped_column(
        JSONB,
        default=list
    )

    test_data: Mapped[dict] = mapped_column(
        JSONB,
        default=dict
    )

    manual_steps: Mapped[list] = mapped_column(
        JSONB,
        default=list
    )

    automation_steps: Mapped[list] = mapped_column(
        JSONB,
        default=list
    )

    expected_result: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    automation_supported: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )

    approval_status: Mapped[str] = mapped_column(
        String(20),
        server_default="PENDING"
    )

    requires_review: Mapped[bool] = mapped_column(
        Boolean,
        default=True
    )

    reviewed_by: Mapped[str | None] = mapped_column(
        String(150)
    )

    review_comments: Mapped[str | None] = mapped_column(
        Text
    )

    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )