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


class TestScenario(Base):

    __tablename__ = "test_scenarios"

    __table_args__ = (
        UniqueConstraint(
            "generation_id",
            "scenario_id",
            name="uq_scenario_generation"
        ),

        CheckConstraint(
            "scenario_type IN ('Positive', 'Negative')",
            name="ck_scenario_type"
        ),

        CheckConstraint(
            "priority IN ('High', 'Medium', 'Low')",
            name="ck_scenario_priority"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    scan_id: Mapped[int] = mapped_column(
        ForeignKey("website_scans.id"),
        nullable=False,
        index=True
    )

    generation_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    scenario_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    title: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text
    )

    scenario_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    technique: Mapped[str | None] = mapped_column(
        String(150)
    )

    priority: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    expected_behavior: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    requires_review: Mapped[bool] = mapped_column(
        Boolean,
        default=True
    )

    scenario_data: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )